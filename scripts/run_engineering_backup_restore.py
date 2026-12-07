"""Bounded PostgreSQL backup/restore and role drill using a private temp cluster."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import secrets
import shutil
import socket
import subprocess
import tempfile
import uuid
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUN_ID = "p08-backup-" + uuid.uuid4().hex[:12]


def emit(event: str, **fields: object) -> None:
    print(
        json.dumps(
            {"run_id": RUN_ID, "utc": datetime.now(UTC).isoformat(), "event": event, **fields}
        ),
        flush=True,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pg-bin", required=True, type=Path)
    args = parser.parse_args()
    pg_bin = args.pg_bin.resolve()
    tools = {
        name: pg_bin / (name + (".exe" if os.name == "nt" else ""))
        for name in ("initdb", "pg_ctl", "psql", "createdb", "pg_dump", "pg_restore")
    }
    if not all(path.is_file() for path in tools.values()):
        raise SystemExit("Missing PostgreSQL client or server tools")
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]

    root = Path(tempfile.mkdtemp(prefix="p08-backup-lab-"))
    data = root / "cluster"
    password_file = root / "init-password"
    password = secrets.token_urlsafe(32)
    password_file.write_text(password + "\n", encoding="ascii")
    env = {key: value for key, value in os.environ.items() if not key.upper().startswith("PG")}
    env.update(
        PGHOST="127.0.0.1",
        PGPORT=str(port),
        PGUSER="airflow",
        PGPASSWORD=password,
        PGCONNECT_TIMEOUT="5",
    )
    initialized = False
    started = False

    def run(tool: str, *argv: str, expected_denial: bool = False) -> str:
        if tool == "pg_ctl":
            # Windows server descendants can inherit capture pipes. Use a file
            # for control commands, not PIPE, so communicate cannot hang.
            control_log = root / "pg-control.log"
            with control_log.open("ab") as handle:
                result = subprocess.run(
                    [str(tools[tool]), *argv],
                    env=env,
                    stdin=subprocess.DEVNULL,
                    stdout=handle,
                    stderr=subprocess.STDOUT,
                    timeout=45,
                    check=False,
                )
            if result.returncode != 0:
                raise RuntimeError(f"pg_ctl exit={result.returncode}")
            return ""
        result = subprocess.run(
            [str(tools[tool]), *argv],
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=120,
            check=False,
        )
        if expected_denial:
            if result.returncode == 0 or "42501" not in result.stderr:
                raise RuntimeError("Expected insufficient privilege (42501)")
            return "DENIED_42501"
        if result.returncode != 0:
            detail = (result.stderr or result.stdout)[-1800:]
            detail = detail.replace(password, "<redacted>").replace(str(root), "<lab>")
            raise RuntimeError(f"{tool} exit={result.returncode}: {detail}")
        return result.stdout.strip()

    def sql(db: str, query: str, *, deny: bool = False) -> str:
        return run(
            "psql",
            "-X",
            "-q",
            "-A",
            "-t",
            "-v",
            "ON_ERROR_STOP=1",
            "-v",
            "VERBOSITY=verbose",
            "-d",
            db,
            "-c",
            query,
            expected_denial=deny,
        )

    def snapshot(db: str) -> tuple[str, str, str]:
        totals = sql(db, "SELECT count(*),sum(amount) FROM analytics_marts.backup_drill_sales")
        payload = sql(
            db,
            "COPY (SELECT sale_id,amount FROM analytics_marts.backup_drill_sales "
            "ORDER BY sale_id) TO STDOUT WITH CSV HEADER",
        )
        tables = sql(
            db,
            "SELECT count(*) FROM pg_tables WHERE schemaname IN "
            "('raw','audit','analytics_staging','analytics_identity',"
            "'analytics_intermediate','analytics_marts')",
        )
        return totals, hashlib.sha256(payload.encode()).hexdigest(), tables

    def check_access(db: str) -> None:
        prefix = "SET ROLE ecommerce_analytics_reader; "
        if sql(db, prefix + "SELECT count(*) FROM analytics_marts.backup_drill_sales") != "3":
            raise RuntimeError("Reader cannot see expected mart rows")
        denied = [
            sql(db, prefix + "SELECT count(*) FROM raw.orders", deny=True),
            sql(db, prefix + "SELECT count(*) FROM audit.ingestion_runs", deny=True),
            sql(
                db,
                prefix + "INSERT INTO analytics_marts.backup_drill_sales VALUES ('X',1)",
                deny=True,
            ),
        ]
        emit("ACCESS_VERIFIED", database=db, mart_read="ALLOWED", denied=denied)

    try:
        run(
            "initdb",
            "-D",
            str(data),
            "-U",
            "airflow",
            "--auth=scram-sha-256",
            "--encoding=UTF8",
            "--no-locale",
            "--pwfile",
            str(password_file),
        )
        initialized = True
        password_file.unlink()
        run(
            "pg_ctl",
            "-D",
            str(data),
            "-l",
            str(root / "server.log"),
            "-o",
            f"-h 127.0.0.1 -p {port}" + (" -k " + str(root) if os.name != "nt" else ""),
            "-w",
            "-t",
            "30",
            "start",
        )
        started = True
        emit(
            "START",
            mode="ISOLATED_LOCAL_SYNTHETIC",
            postgres=sql("postgres", "SHOW server_version"),
        )
        run("createdb", "ecommerce")
        for migration in sorted((ROOT / "database/schema").glob("*.sql")):
            run(
                "psql", "-X", "-q", "-v", "ON_ERROR_STOP=1", "-d", "ecommerce", "-f", str(migration)
            )
        sql(
            "ecommerce",
            "SET ROLE ecommerce_transformer; "
            "CREATE TABLE analytics_marts.backup_drill_sales "
            "(sale_id text PRIMARY KEY, amount numeric(18,2) NOT NULL); "
            "INSERT INTO analytics_marts.backup_drill_sales VALUES "
            "('SYN-A',100.00),('SYN-B',250.00),('SYN-C',0.00); RESET ROLE",
        )
        before = snapshot("ecommerce")
        if before[0] != "3|350.00":
            raise RuntimeError("Unexpected source totals")
        check_access("ecommerce")
        archive = root / "synthetic.dump"
        run("pg_dump", "-Fc", "-f", str(archive), "ecommerce")
        archive_hash = hashlib.sha256(archive.read_bytes()).hexdigest()
        if archive.stat().st_size == 0:
            raise RuntimeError("Empty backup")
        emit(
            "BACKUP",
            archive_bytes=archive.stat().st_size,
            archive_sha256=archive_hash,
            source_rows=3,
            source_total="350.00",
            table_count=int(before[2]),
        )
        run("createdb", "ecommerce_recovered")
        run(
            "pg_restore",
            "--exit-on-error",
            "--single-transaction",
            "-d",
            "ecommerce_recovered",
            str(archive),
        )
        # Database-level ACLs are not recreated by a non-create pg_restore.
        sql(
            "ecommerce_recovered",
            "REVOKE ALL ON DATABASE ecommerce_recovered FROM PUBLIC; "
            "GRANT CONNECT ON DATABASE ecommerce_recovered TO ecommerce_ingest_writer, "
            "ecommerce_transformer, ecommerce_analytics_reader; "
            "GRANT TEMPORARY ON DATABASE ecommerce_recovered TO ecommerce_transformer",
        )
        after = snapshot("ecommerce_recovered")
        if before != after or snapshot("ecommerce") != before:
            raise RuntimeError("Restored data or source differs")
        check_access("ecommerce_recovered")
        emit(
            "RESTORE_VERIFIED",
            rows=3,
            total="350.00",
            content_sha256=after[1],
            source_hash_matches=True,
            table_count=int(after[2]),
            source_unchanged=True,
            role_scope="same-cluster roles; database ACL reapplied",
            status="PASS",
        )
    finally:
        if password_file.exists():
            password_file.unlink()
        if initialized:
            status = subprocess.run(
                [str(tools["pg_ctl"]), "-D", str(data), "status"],
                env=env,
                capture_output=True,
                check=False,
                timeout=10,
            )
            if started or status.returncode == 0:
                run("pg_ctl", "-D", str(data), "-m", "fast", "-w", "-t", "30", "stop")
        shutil.rmtree(root)
        emit("CLEANUP", isolated_cluster_removed=True, cloud_calls=0)


if __name__ == "__main__":
    main()
