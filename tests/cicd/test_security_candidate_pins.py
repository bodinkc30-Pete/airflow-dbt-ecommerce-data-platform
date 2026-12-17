import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_candidate_pins_are_exact_and_in_same_install():
    pins = (ROOT / "requirements-security-candidate.txt").read_text().splitlines()
    assert {x for x in pins if x and not x.startswith("#")} == {
        "Authlib==1.9.1", "GitPython==3.2.1", "PyJWT==2.14.0",
        "anyio==4.14.2", "certifi==2026.10.18",
        "litellm==1.100.4", "snowflake-connector-python==4.8.1", "filelock==4.2.1",
        "uv==0.13.4", "dnspython==2.9.2", "urllib3==2.8.0",
    }
    docker = (ROOT / "Dockerfile").read_text()
    assert docker.count("RUN pip install") == 1
    assert "-r /tmp/requirements-security-candidate.txt" in docker
    assert "-r /tmp/requirements-airflow-cloud.txt" in docker
    cloud_pins = (ROOT / "requirements-airflow-cloud.txt").read_text().splitlines()
    assert "boto3==1.43.1" in cloud_pins
    assert '"apache-airflow==${AIRFLOW_VERSION}"' in docker


def test_dbt_sqlparse_security_pins():
    requirements = (ROOT / "requirements-dbt.txt").read_text().splitlines()
    manifest = tomllib.loads((ROOT / "pyproject.toml").read_text())
    lock = tomllib.loads((ROOT / "uv.lock").read_text())
    expected = {"dbt-core": "1.12.8", "sqlparse": "0.6.0"}
    for name, version in expected.items():
        pin = f"{name}=={version}"
        assert pin in requirements
        assert pin in manifest["project"]["dependencies"]
        resolved = {pkg["version"] for pkg in lock["package"] if pkg["name"] == name}
        assert resolved == {version}
