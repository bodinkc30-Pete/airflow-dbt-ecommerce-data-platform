from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_candidate_pins_are_exact_and_in_same_install():
    pins = (ROOT / "requirements-security-candidate.txt").read_text().splitlines()
    assert {x for x in pins if x and not x.startswith("#")} == {
        "Authlib==1.9.1", "GitPython==3.2.1", "PyJWT==2.14.0",
        "anyio==4.14.2", "certifi==2026.10.18",
        "litellm==1.100.4", "snowflake-connector-python==4.7.1",
        "uv==0.13.4", "dnspython==2.9.2", "urllib3==2.8.0",
        "filelock==4.2.1", "sqlparse==0.6.0",
    }
    docker = (ROOT / "Dockerfile").read_text()
    assert docker.count("RUN pip install") == 1
    assert "-r /tmp/requirements-security-candidate.txt" in docker
    assert '"apache-airflow==${AIRFLOW_VERSION}"' in docker
