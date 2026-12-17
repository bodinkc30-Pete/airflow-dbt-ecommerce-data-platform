import json

import pytest

from scripts.audit_dhi_inventory import build_queries, query_all, summarize
from scripts.check_grype_coverage import CONTROL_PACKAGE, CONTROL_VERSION


def test_full_inventory_includes_held_and_excludes_external_queries(tmp_path):
    control = (CONTROL_PACKAGE, CONTROL_VERSION, "amd64")
    (tmp_path / "dpkg-inventory.tsv").write_text(
        "\t".join((*control, "hold ok installed")) + "\n"
        "external\t1.2\tamd64\tinstall ok installed\n"
    )
    (tmp_path / "image-layers.json").write_text(json.dumps(["sha256:test"]))
    sbom = {
        "distro": {"id": "dhi", "versionID": "13"},
        "source": {"metadata": {"layers": [{"digest": "sha256:test"}]}},
        "artifacts": [{
            "type": "deb", "name": CONTROL_PACKAGE, "version": CONTROL_VERSION,
            "metadata": {"architecture": "amd64", "maintainer": "DHI <dhi@docker.com>"},
        }, {
            "type": "deb", "name": "external", "version": "1.2",
            "metadata": {"architecture": "amd64", "maintainer": "External vendor"},
        }],
    }
    (tmp_path / "syft.json").write_text(json.dumps(sbom))
    entries, keys, sha = build_queries(tmp_path)
    assert keys == [(CONTROL_PACKAGE, CONTROL_VERSION)]
    results = {keys[0]: {"DHI-y5nt-r5vm-iv7k-k5aw": {"id": "DHI-y5nt-r5vm-iv7k-k5aw"}}}
    report = summarize(entries, results, sha)
    assert report["installed_count"] == 2
    assert report["dhi_maintainer_package_count"] == 1
    assert report["external_or_unknown_count"] == 1
    assert report["known_control_returned"] is True
    assert report["release_authorized"] is False


def test_osv_pagination_and_dedup():
    keys = [("a", "1"), ("b", "2")]
    requests = []

    def fake(queries):
        requests.append(queries)
        if len(requests) == 1:
            return [
                {"vulns": [{"id": "one"}], "next_page_token": "next"},
                {"vulns": []},
            ]
        assert len(queries) == 1 and queries[0]["page_token"] == "next"
        return [{"vulns": [{"id": "one"}, {"id": "two"}]}]

    results, pages = query_all(keys, request=fake)
    assert len(pages) == 2
    assert set(results[("a", "1")]) == {"one", "two"}
    assert results[("b", "2")] == {}


def test_incomplete_or_repeated_osv_response_fails_closed():
    with pytest.raises(ValueError, match="result count"):
        query_all([("a", "1")], request=lambda _: [])
    with pytest.raises(ValueError, match="repeated pagination"):
        query_all(
            [("a", "1")], request=lambda _: [{"next_page_token": "same"}]
        )
