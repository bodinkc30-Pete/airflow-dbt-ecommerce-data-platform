"""Compare independent scanner reports; never grant release authorization."""

import collections
import json
import os
import sys
from pathlib import Path

HIGH_SEVERITIES = {"HIGH", "CRITICAL"}
TARGETS = {"sudo", "curl", "libcurl4t64", "wget", "linux-libc-dev", "setuptools"}


def count_rows(rows):
    return dict(sorted(collections.Counter(row["severity"] for row in rows).items()))


def trivy_rows(report):
    if not isinstance(report.get("Results"), list) or not report["Results"]:
        raise ValueError("Missing Trivy Results")
    rows = []
    for result in report["Results"]:
        for match in result.get("Vulnerabilities") or []:
            rows.append({
                "package": match["PkgName"],
                "version": match["InstalledVersion"],
                "id": match["VulnerabilityID"],
                "severity": match["Severity"].upper(),
                "namespace": result.get("Type", ""),
            })
    return rows


def grype_rows(report):
    if not isinstance(report.get("matches"), list) or not report.get("source"):
        raise ValueError("Missing Grype matches or source")
    rows = []
    for match in report["matches"]:
        vuln = match["vulnerability"]
        artifact = match["artifact"]
        rows.append({
            "package": artifact["name"],
            "version": artifact["version"],
            "id": vuln["id"],
            "severity": vuln["severity"].upper(),
            "namespace": vuln.get("namespace", ""),
            "related_ids": sorted({
                v["id"] for v in match.get("relatedVulnerabilities") or [] if v.get("id")
            }),
        })
    return rows


def compare(directory):
    trivy = json.loads((directory / "trivy.json").read_text(encoding="utf-8"))
    grype = json.loads((directory / "grype.json").read_text(encoding="utf-8"))
    t_rows = trivy_rows(trivy)
    g_rows = grype_rows(grype)
    t_high = [row for row in t_rows if row["severity"] in HIGH_SEVERITIES]
    g_high = [row for row in g_rows if row["severity"] in HIGH_SEVERITIES]
    source_target = grype["source"].get("target") or {}
    return {
        "image_identity": (directory / "image-identity.txt").read_text().strip(),
        "os_release": (directory / "os-release.txt").read_text().strip(),
        "trivy_image_id": trivy.get("Metadata", {}).get("ImageID"),
        "grype_image_id": source_target.get("imageID") if isinstance(source_target, dict) else None,
        "trivy_outcome": os.environ.get("TRIVY_OUTCOME", "unknown"),
        "grype_outcome": os.environ.get("GRYPE_OUTCOME", "unknown"),
        "trivy_high_critical": count_rows(t_high),
        "grype_high_critical": count_rows(g_high),
        "grype_all_severities": count_rows(g_rows),
        "grype_high_critical_namespaces": dict(sorted(collections.Counter(
            row["namespace"] for row in g_high
        ).items())),
        "trivy_selected_packages": [row for row in t_rows if row["package"] in TARGETS],
        "grype_selected_packages": [row for row in g_rows if row["package"] in TARGETS],
        "release_authorized": False,
        "interpretation": (
            "Counts are scanner-specific match rows, not equivalent unique vulnerabilities. "
            "Different namespaces, package mappings, severity, and database updates may differ. "
            "No finding is dismissed and no gate is weakened by this report."
        ),
    }


def main():
    directory = Path(sys.argv[1])
    output = directory / "scanner-comparison.json"
    try:
        result = compare(directory)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        output.write_text(json.dumps({
            "error": str(exc),
            "release_authorized": False,
            "interpretation": "Incomplete diagnostic; do not infer a pass.",
        }, indent=2), encoding="utf-8")
        raise
    output.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps({
        key: result[key] for key in (
            "trivy_high_critical", "grype_high_critical", "grype_high_critical_namespaces",
            "release_authorized",
        )
    }, indent=2))


if __name__ == "__main__":
    main()
