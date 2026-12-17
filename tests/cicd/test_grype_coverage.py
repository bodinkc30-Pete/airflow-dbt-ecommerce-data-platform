import json
from pathlib import Path

import pytest

from scripts.check_grype_coverage import CONTROL_PACKAGE, CONTROL_VERSION, check, inventory_rows

ROOT = Path(__file__).resolve().parents[2]


def fixture(tmp_path, *, catalog=True, matched=True, layers=True):
    (tmp_path / "dpkg-inventory.tsv").write_text(
        f"{CONTROL_PACKAGE}\t{CONTROL_VERSION}\tamd64\tinstall ok installed\n"
    )
    (tmp_path / "image-layers.json").write_text(json.dumps(["sha256:expected"]))
    sbom = {
        "source": {"metadata": {"layers": [{"digest": (
            "sha256:expected" if layers else "sha256:wrong"
        )}]}},
        "distro": {"id": "dhi"},
        "artifacts": ([{
            "name": CONTROL_PACKAGE, "version": CONTROL_VERSION, "type": "deb",
            "metadata": {"architecture": "amd64"},
        }] if catalog else []),
    }
    grype = {"matches": ([{
        "artifact": {"name": CONTROL_PACKAGE, "version": CONTROL_VERSION},
        "vulnerability": {
            "id": "DHI-y5nt-r5vm-iv7k-k5aw", "severity": "Critical", "namespace": "dhi",
        },
    }] if matched else [])}
    (tmp_path / "syft.json").write_text(json.dumps(sbom))
    (tmp_path / "grype-sbom.json").write_text(json.dumps(grype))


def test_complete_catalog_and_positive_match(tmp_path):
    fixture(tmp_path)
    result = check(tmp_path)
    assert result["exact_matches"] == 1
    assert result["coverage_positive_control_passed"]
    assert result["release_authorized"] is False


def test_empty_grype_does_not_pass(tmp_path):
    fixture(tmp_path, matched=False)
    result = check(tmp_path)
    assert result["control_in_sbom"]
    assert not result["control_matches"]
    assert not result["coverage_positive_control_passed"]


def test_catalog_omission_does_not_pass(tmp_path):
    fixture(tmp_path, catalog=False)
    result = check(tmp_path)
    assert result["missing"]
    assert not result["coverage_positive_control_passed"]


def test_layer_mismatch_does_not_pass(tmp_path):
    fixture(tmp_path, layers=False)
    assert not check(tmp_path)["coverage_positive_control_passed"]


def test_coverage_workflow_preserves_strict_scan():
    workflow = (ROOT / ".github/workflows/neo-grype-coverage.yml").read_text()
    original = (ROOT / ".github/workflows/neo-security-pilot.yml").read_text()
    assert "--fail-on high" in workflow
    assert "sha256sum --check" in workflow
    assert "continue-on-error" not in workflow
    assert "docker push" not in workflow
    assert "apt-get -s install" in workflow
    assert "apt-get install" not in workflow
    assert "apt-mark showhold" in workflow
    assert "apt-mark unhold" not in workflow
    assert "--allow-change-held-packages" not in workflow
    assert "ignore-unfixed: 'false'" in original
    assert "exit-code: '1'" in original


def test_held_packages_count_as_installed(tmp_path):
    path = tmp_path / "dpkg-inventory.tsv"
    path.write_text(
        "python-3.12\t3.12.16-10\tamd64\thold ok installed\n"
        "libxml2:amd64\t2.9.14\tamd64\tinstall ok installed\n"
        "removed\t1.0\tamd64\tdeinstall ok config-files\n"
    )
    assert inventory_rows(path) == {
        ("python-3.12", "3.12.16-10", "amd64"), ("libxml2", "2.9.14", "amd64"),
    }


def test_unhealthy_installed_package_fails_closed(tmp_path):
    path = tmp_path / "dpkg-inventory.tsv"
    path.write_text("bad\t1.0\tamd64\tinstall reinstreq installed\n")
    with pytest.raises(ValueError, match="dpkg error flag"):
        inventory_rows(path)
