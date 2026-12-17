"""Audit OS package coverage and an independently confirmed DHI positive control."""

import hashlib
import json
import os
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

CONTROL_PACKAGE = "libxml2"
CONTROL_VERSION = "2.12.7+dfsg+really2.9.14-2.1+deb13u3+dhi3"
CONTROL_IDS = {"DHI-y5nt-r5vm-iv7k-k5aw", "CVE-2026-6653"}


def load(directory, name):
    return json.loads((directory / name).read_text(encoding="utf-8"))


def inventory_rows(path):
    result = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        name, version, architecture, status = line.split("\t")
        # dpkg Status = desired selection, error flag, current state.
        # A held package is installed; do not confuse selection with state.
        _, error, state = status.split()
        if state == "installed":
            if error != "ok":
                raise ValueError(f"Installed package has a dpkg error flag: {name}")
            result.add((name.split(":")[0], version, architecture))
    if not result:
        raise ValueError("No installed dpkg packages")
    return result


def catalog_rows(sbom):
    rows = set()
    for artifact in sbom["artifacts"]:
        if artifact.get("type") != "deb":
            continue
        metadata = artifact.get("metadata") or {}
        arch = metadata.get("architecture")
        if not arch:
            arch = parse_qs(urlsplit(artifact.get("purl") or "").query).get("arch", [""])[0]
        rows.add((artifact["name"].split(":")[0], artifact["version"], arch))
    return rows


def check(directory):
    sbom = load(directory, "syft.json")
    grype = load(directory, "grype-sbom.json")
    expected_layers = load(directory, "image-layers.json")
    source_meta = sbom.get("source", {}).get("metadata") or {}
    actual_layers = [layer["digest"] for layer in source_meta.get("layers") or []]
    distro = sbom.get("distro") or {}
    distro_is_dhi = (distro.get("id") or distro.get("name")) == "dhi"
    installed = inventory_rows(directory / "dpkg-inventory.tsv")
    cataloged = catalog_rows(sbom)
    missing = sorted(installed - cataloged)
    extra = sorted(cataloged - installed)
    control_inventory = any(
        row[:2] == (CONTROL_PACKAGE, CONTROL_VERSION) for row in installed
    )
    control_catalog = any(
        row[:2] == (CONTROL_PACKAGE, CONTROL_VERSION) for row in cataloged
    )
    matches = grype.get("matches")
    if not isinstance(matches, list):
        raise ValueError("Grype report missing matches")
    positive_matches = []
    for match in matches:
        artifact = match["artifact"]
        if (artifact["name"], artifact["version"]) != (CONTROL_PACKAGE, CONTROL_VERSION):
            continue
        vulnerability = match["vulnerability"]
        ids = {vulnerability["id"]}
        ids.update(v["id"] for v in match.get("relatedVulnerabilities") or [])
        if ids & CONTROL_IDS:
            positive_matches.append({
                "id": vulnerability["id"], "severity": vulnerability["severity"],
                "namespace": vulnerability.get("namespace"), "related": sorted(ids),
            })
    layers_equal = bool(expected_layers) and expected_layers == actual_layers
    db_search = {}
    for name in ("grype-db-control.json", "grype-db-cve.json"):
        path = directory / name
        if path.is_file() and path.stat().st_size:
            obj = json.loads(path.read_text(encoding="utf-8"))
            db_search[name] = {
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                "json_type": type(obj).__name__,
                "top_level_keys": sorted(obj) if isinstance(obj, dict) else None,
                "list_length": len(obj) if isinstance(obj, list) else None,
            }
    passed = (
        layers_equal and distro_is_dhi and not missing and not extra
        and control_inventory and control_catalog and bool(positive_matches)
    )
    return {
        "expected_layer_count": len(expected_layers),
        "catalog_layer_count": len(actual_layers),
        "layer_order_equal": layers_equal,
        "sbom_distro": distro, "distro_is_dhi": distro_is_dhi,
        "dpkg_package_count": len(installed), "sbom_deb_package_count": len(cataloged),
        "exact_matches": len(installed & cataloged),
        "missing": missing, "extra": extra,
        "control_package": CONTROL_PACKAGE, "control_version": CONTROL_VERSION,
        "control_ids": sorted(CONTROL_IDS),
        "control_in_dpkg": control_inventory, "control_in_sbom": control_catalog,
        "control_matches": positive_matches,
        "grype_db_probe": db_search,
        "grype_scan_outcome": os.environ.get("SCAN_OUTCOME", "unknown"),
        "db_probe_outcome": os.environ.get("DB_PROBE_OUTCOME", "unknown"),
        "coverage_positive_control_passed": passed,
        "release_authorized": False,
        "interpretation": "Coverage diagnostic only; the strict Trivy gate is unchanged.",
    }


def main():
    directory = Path(sys.argv[1])
    path = directory / "grype-coverage.json"
    try:
        result = check(directory)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        path.write_text(json.dumps({
            "error": str(exc), "coverage_positive_control_passed": False,
            "release_authorized": False,
        }, indent=2), encoding="utf-8")
        raise
    path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps({
        key: result[key] for key in (
            "layer_order_equal", "dpkg_package_count", "sbom_deb_package_count",
            "exact_matches", "control_in_dpkg", "control_in_sbom", "control_matches",
            "coverage_positive_control_passed", "release_authorized",
        )
    }, indent=2))
    if not result["coverage_positive_control_passed"]:
        raise SystemExit("BLOCKED: OS inventory or positive control is not verified")


if __name__ == "__main__":
    main()
