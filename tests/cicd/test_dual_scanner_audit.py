import json
from pathlib import Path

import pytest

from scripts.compare_security_scanners import compare, grype_rows, trivy_rows

ROOT = Path(__file__).resolve().parents[2]


def test_scanners_keep_distinct_rows_and_do_not_authorize_release(tmp_path):
    trivy = {
        "Metadata": {"ImageID": "sha256:example"},
        "Results": [{
            "Type": "debian",
            "Vulnerabilities": [{
                "PkgName": "sudo", "InstalledVersion": "1", "VulnerabilityID": "CVE-example",
                "Severity": "HIGH",
            }],
        }],
    }
    grype = {
        "source": {"target": {"imageID": "sha256:example"}},
        "matches": [{
            "artifact": {"name": "curl", "version": "2"},
            "vulnerability": {"id": "DHI-example", "severity": "Critical", "namespace": "dhi"},
            "relatedVulnerabilities": [{"id": "CVE-example"}],
        }, {
            "artifact": {"name": "wget", "version": "3"},
            "vulnerability": {"id": "different", "severity": "Low", "namespace": "dhi"},
        }],
    }
    (tmp_path / "trivy.json").write_text(json.dumps(trivy))
    (tmp_path / "grype.json").write_text(json.dumps(grype))
    (tmp_path / "image-identity.txt").write_text("sha256:example 10")
    (tmp_path / "os-release.txt").write_text("ID=dhi")
    report = compare(tmp_path)
    assert report["trivy_high_critical"] == {"HIGH": 1}
    assert report["grype_high_critical"] == {"CRITICAL": 1}
    assert report["grype_all_severities"] == {"CRITICAL": 1, "LOW": 1}
    assert report["grype_selected_packages"][0]["related_ids"] == ["CVE-example"]
    assert report["release_authorized"] is False


def test_incomplete_scans_fail_closed(tmp_path):
    with pytest.raises(ValueError):
        trivy_rows({"Results": []})
    with pytest.raises(ValueError):
        grype_rows({"matches": []})
    with pytest.raises(FileNotFoundError):
        compare(tmp_path)


def test_dual_audit_does_not_filter_or_push():
    workflow = (ROOT / ".github/workflows/neo-dhi-dual-scanner.yml").read_text()
    assert "contents: read" in workflow
    assert "persist-credentials: false" in workflow
    assert "--ignore-unfixed=false" in workflow
    assert "--exit-code 1" in workflow
    assert "--fail-on high" in workflow
    assert "--only-fixed" not in workflow
    assert "continue-on-error" not in workflow
    assert "docker push" not in workflow
    assert "sha256sum --check" in workflow
    assert "steps.build.outcome == 'success'" in workflow
