# P08 targeted DHI package evidence — diagnostic only

## libattr1 isolated result (19 December 2026)

- Source application and previous targeted preflight: `4efa5dd1dc9529260a790427405e6eafda6ad899` / [Run 50110021257](https://github.com/bodinkc30-Pete/airflow-dbt-ecommerce-data-platform/actions/runs/50110021257).
- Isolated experiment commit: [9ed882c](https://github.com/bodinkc30-Pete/airflow-dbt-ecommerce-data-platform/commit/9ed882cfda2af531eaa53a79cee37fd4f7d1b7b1); [Run 50487146106](https://github.com/bodinkc30-Pete/airflow-dbt-ecommerce-data-platform/actions/runs/50487146106), job 155781548900.
- Installed `libattr1` only: `1:2.5.2-3+deb13u0+dhi1` → `1:2.5.2-3+deb13u0+dhi2`. Package delta, held packages, Python inventory, original layer lineage, Config field hashes, non-root synthetic xattr, library load, application imports and pip consistency all passed. getfattr/setfattr absent in both images; vulnerability-specific exploit reproduction was not performed.
- [DHI-swzr-ifv6-yvjw-hdry / CVE-2026-54371](https://osv.dev/vulnerability/DHI-swzr-ifv6-yvjw-hdry) lists the latter fixed source-package version; this is vendor-version evidence, not proof that a reachable exploit was reproduced, blocked, or that the application is safe.
- Frozen Trivy DB comparison: both before/after HIGH 126, CRITICAL 2, total 128; both exit 1. Strict security gate FAILED. No differences in overall counts; finding-level equivalence not established.
- Artifact `neo-p08-libattr1-isolated`, ID 17309736262, SHA-256 `9821937c86fda87499b5f8583bffeeb9e11402394b9d479609eac8f45b6a961a`, expires 26 December 2026 UTC. Evidence is the actual hosted job log and artifact metadata; this note does not claim to have downloaded or independently verified the archive bytes.
- Full PostgreSQL/dbt/Airflow DAG regression and a system-specific production security acceptance were not performed in this diagnostic. No main, application Dockerfile, or release workflow modification; no image pushed or deployed. Rollback: discard the isolated branch candidate; no production state was changed.

## Next isolated experiment

Cyrus SASL source-package group: `libsasl2-2`, `libsasl2-modules`, `libsasl2-modules-db`, `sasl2-bin`.
Preflight confirms prior `2.1.28+dfsg1-9+deb13u0+dhi2`, candidate `2.1.28+dfsg1-9+deb13u0+dhi3`; apt simulation proposed exactly four upgrades and no new installs/removals. [DHI-lj4q-xsdz-xu4u-q3j6 / CVE-2026-107161](https://osv.dev/vulnerability/DHI-lj4q-xsdz-xu4u-q3j6) specifies this fixed version. Test from unchanged application baseline, not the patched libattr image. Check exact version delta, runtime controls, frozen Trivy DB with finding-level delta and targeted independent OSV positive control. No release authorization; strict gate remains intact.