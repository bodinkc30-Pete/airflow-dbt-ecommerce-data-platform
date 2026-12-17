"""Independent OSV advisory inventory; diagnostic only, not release authorization."""

import hashlib
import json
import sys
import urllib.request
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from scripts.check_grype_coverage import (
    CONTROL_IDS,
    CONTROL_PACKAGE,
    CONTROL_VERSION,
    inventory_rows,
)

ECOSYSTEM = "Docker Hardened Images:Debian:13"
ENDPOINT = "https://api.osv.dev/v1/querybatch"


def build_queries(directory):
    sbom_file = directory / "syft.json"
    sbom = json.loads(sbom_file.read_text(encoding="utf-8"))
    distro = sbom.get("distro") or {}
    if distro.get("id") != "dhi" or distro.get("versionID") != "13":
        raise ValueError("Expected DHI Debian 13 distro metadata")
    expected_layers = json.loads((directory / "image-layers.json").read_text(encoding="utf-8"))
    observed = sbom["source"]["metadata"]["layers"]
    if not expected_layers or [a["digest"] for a in observed] != expected_layers:
        raise ValueError("SBOM layers do not match the captured image")
    installed = inventory_rows(directory / "dpkg-inventory.tsv")
    entries = {}
    for artifact in sbom["artifacts"]:
        if artifact.get("type") != "deb":
            continue
        meta = artifact.get("metadata") or {}
        arch = meta.get("architecture")
        if not arch:
            arch = parse_qs(urlsplit(artifact.get("purl") or "").query).get("arch", [""])[0]
        name = artifact["name"].split(":")[0]
        version = artifact["version"]
        key = (name, version, arch)
        source = meta.get("source") or name
        source_version = meta.get("sourceVersion") or version
        maintainer = meta.get("maintainer") or ""
        dhi = "dhi@docker.com" in maintainer.lower()
        entry = {
            "name": name, "version": version, "architecture": arch,
            "source": source, "source_version": source_version,
            "maintainer": maintainer, "classified_as_dhi_by_maintainer": dhi,
            "query_keys": sorted({(name, version), (source, source_version)}) if dhi else [],
        }
        if key in entries and entries[key] != entry:
            raise ValueError(f"Conflicting SBOM metadata for {key}")
        entries[key] = entry
    if set(entries) != installed:
        raise ValueError("SBOM and dpkg inventory differ; independent query blocked")
    if not any(entry["classified_as_dhi_by_maintainer"] for entry in entries.values()):
        raise ValueError("No DHI-maintained package metadata")
    keys = sorted({key for entry in entries.values() for key in entry["query_keys"]})
    return entries, keys, hashlib.sha256(sbom_file.read_bytes()).hexdigest()


def request_batch(queries):
    request = urllib.request.Request(
        ENDPOINT, json.dumps({"queries": queries}).encode("utf-8"),
        headers={"Content-Type": "application/json"}, method="POST",
    )
    with urllib.request.urlopen(request, timeout=45) as response:
        return json.load(response)["results"]


def query_all(keys, request=request_batch):
    results = {key: {} for key in keys}
    pages = []
    for start in range(0, len(keys), 50):
        outstanding = [(key, None) for key in keys[start:start + 50]]
        seen_tokens = set()
        while outstanding:
            queries = []
            for (name, version), token in outstanding:
                q = {"package": {"name": name, "ecosystem": ECOSYSTEM}, "version": version}
                if token:
                    q["page_token"] = token
                queries.append(q)
            response = request(queries)
            if not isinstance(response, list) or len(response) != len(outstanding):
                raise ValueError("OSV result count does not match submitted queries")
            pages.append({"queries": queries, "results": response})
            next_page = []
            for (key, _), row in zip(outstanding, response, strict=True):
                for item in row.get("vulns") or []:
                    results[key][item["id"]] = item
                token = row.get("next_page_token")
                if token:
                    if (key, token) in seen_tokens:
                        raise ValueError("OSV repeated pagination token")
                    seen_tokens.add((key, token))
                    next_page.append((key, token))
            outstanding = next_page
        print(f"Queried {min(start+50, len(keys))}/{len(keys)} exact package/version keys")
    return results, pages


def summarize(entries, results, sbom_sha):
    rows = []
    all_ids = set()
    for entry in sorted(entries.values(), key=lambda v: (v["name"], v["version"])):
        if entry["classified_as_dhi_by_maintainer"]:
            ids = sorted({vid for key in entry["query_keys"] for vid in results[key]})
            all_ids.update(ids)
            state = "vendor_records_returned" if ids else "no_record_returned_not_a_clearance"
        else:
            ids = []
            state = "external_or_unknown_maintainer_separate_review_required"
        rows.append({**entry, "advisory_ids": ids, "state": state})
    controls = [
        row for row in rows
        if (row["name"], row["version"]) == (CONTROL_PACKAGE, CONTROL_VERSION)
    ]
    control_returned = any(set(row["advisory_ids"]) & CONTROL_IDS for row in controls)
    return {
        "queried_at_utc": datetime.now(UTC).isoformat(),
        "sbom_sha256": sbom_sha,
        "installed_count": len(rows),
        "dhi_maintainer_package_count": sum(v["classified_as_dhi_by_maintainer"] for v in rows),
        "external_or_unknown_count": sum(not v["classified_as_dhi_by_maintainer"] for v in rows),
        "query_key_count": len(results),
        "packages_with_vendor_records": sum(bool(v["advisory_ids"]) for v in rows),
        "unique_vendor_ids": len(all_ids),
        "known_control_returned": control_returned,
        "rows": rows,
        "release_authorized": False,
        "interpretation": (
            "Maintainer classification is not cryptographic provenance. OSV records are "
            "not unique CVE counts or exploitability decisions. No result is not clearance. "
            "External packages, language ecosystems, and the strict Trivy gate remain in scope."
        ),
    }


def main():
    directory = Path(sys.argv[1])
    output = Path(sys.argv[2]) if len(sys.argv) > 2 else directory / "dhi-inventory-audit.json"
    try:
        entries, keys, sha = build_queries(directory)
        results, pages = query_all(keys)
        report = summarize(entries, results, sha)
        output.with_name("dhi-query-pages.json").write_text(
            json.dumps(pages, indent=2), encoding="utf-8"
        )
    except (OSError, ValueError, KeyError, TypeError) as exc:
        output.write_text(json.dumps({
            "error": str(exc), "release_authorized": False,
        }, indent=2), encoding="utf-8")
        raise
    output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "rows"}, indent=2))
    if not report["known_control_returned"]:
        raise SystemExit("BLOCKED: independently confirmed DHI record not returned")


if __name__ == "__main__":
    main()
