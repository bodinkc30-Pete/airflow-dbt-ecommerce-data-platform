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


def test_dhi_linux_headers_upgrade_is_bounded():
    docker = (ROOT / "Dockerfile").read_text()
    marker = "# DSA-6716-1: upgrade only the audited DHI Linux userspace headers."
    block = docker.split(marker, 1)[1].split("RUN set -eu;", 1)[1].split("\n\n", 1)[0]
    assert "expected='6.12.122-1+deb13u0+dhi0'" in block
    assert 'test "$target" = "$expected"' in block
    assert "apt-get -s install --no-install-recommends --only-upgrade" in block
    assert "apt-get install -y --no-install-recommends --only-upgrade" in block
    assert "apt-get check" in block
    assert 'linux-libc-dev=$target' in block
    assert "apt-get remove" not in block
    assert "apt-get dist-upgrade" not in block
    assert "test -r /usr/include/linux/version.h" in block
    workflow = (ROOT / ".github/workflows/neo-security-pilot.yml").read_text()
    assert "Verify DHI Linux userspace headers and retained header files" in workflow
    assert "neo-linux-headers.txt" in workflow


def test_dhi_sudo_upgrade_preserves_policy():
    docker = (ROOT / "Dockerfile").read_text()
    marker = "# CVE-2026-150135: upgrade only the audited DHI sudo package."
    block = docker.split(marker, 1)[1].split("RUN set -eu;", 1)[1].split("\n\n", 1)[0]
    assert "expected='1.9.16p2-3+deb13u5+dhi2'" in block
    assert 'test "$target" = "$expected"' in block
    assert "apt-get -s install --no-install-recommends --only-upgrade" in block
    assert "apt-get install -y --no-install-recommends --only-upgrade" in block
    assert 'sudo=$target' in block
    assert "apt-get remove" not in block
    assert "apt-get dist-upgrade" not in block
    assert "visudo -c" in block
    assert "sudoers_before" in block
    assert "sudoers_d_before" in block
    assert "before_mode" in block
    workflow = (ROOT / ".github/workflows/neo-security-pilot.yml").read_text()
    assert "Verify DHI sudo package and policy syntax without elevation" in workflow
    assert "neo-sudo.txt" in workflow

def test_dhi_curl_pair_upgrade_is_bounded():
    docker = (ROOT / "Dockerfile").read_text()
    marker = "# DHI curl advisory backports: upgrade the audited curl/libcurl pair together."
    block = docker.split(marker, 1)[1].split("RUN set -eu;", 1)[1].split("\n\n", 1)[0]
    assert "expected='8.14.1-2+deb13u7+dhi4'" in block
    assert "prior='8.14.1-2+deb13u7+dhi2'" in block
    assert 'test "$target" = "$expected"' in block
    assert "for pkg in curl libcurl4t64" in block
    assert "apt-get -s install --no-install-recommends --only-upgrade" in block
    assert "apt-get install -y --no-install-recommends --only-upgrade" in block
    assert '"curl=$expected" "libcurl4t64=$expected"' in block
    assert '== "Inst"' in block and '== "Conf"' in block
    assert '== "Remv"' in block and '== "Purg"' in block
    assert "apt-get check" in block
    assert "apt-get remove" not in block
    assert "apt-get dist-upgrade" not in block
    workflow = (ROOT / ".github/workflows/neo-security-pilot.yml").read_text()
    assert "Verify DHI curl pair and offline HTTP transfer" in workflow
    assert "neo-curl.txt" in workflow
    assert "libcurl.so.4" in workflow
    assert "returncode == 22" in workflow

def test_dhi_wget_upgrade_is_bounded():
    docker = (ROOT / "Dockerfile").read_text()
    marker = "# DHI wget advisory backport: upgrade only the audited installed package."
    block = docker.split(marker, 1)[1].split("RUN mkdir -p /opt/airflow/auth", 1)[0]
    assert "expected='1.25.0-2+deb13u0+dhi3'" in block
    assert "prior='1.25.0-2+deb13u0+dhi2'" in block
    assert 'test "$target" = "$expected"' in block
    assert "apt-get -s install --no-install-recommends --only-upgrade" in block
    assert "apt-get install -y --no-install-recommends --only-upgrade" in block
    assert '"wget=$expected"' in block
    assert '== "Inst"' in block and '== "Conf"' in block
    assert '== "Remv"' in block and '== "Purg"' in block
    assert "apt-get check" in block
    assert "apt-get remove" not in block
    assert "apt-get dist-upgrade" not in block
    workflow = (ROOT / ".github/workflows/neo-security-pilot.yml").read_text()
    assert "Verify DHI wget version and offline redirect boundary" in workflow
    assert "neo-wget.txt" in workflow
    assert "received['target'] is None" in workflow
    assert "returncode == 8" in workflow
