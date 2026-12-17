import json
from pathlib import Path

from scripts.check_grype_coverage import CONTROL_PACKAGE, CONTROL_VERSION, check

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
    assert "ignore-unfixed: 'false'" in original
    assert "exit-code: '1'" in original
