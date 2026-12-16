FROM apache/airflow:slim-3.3.1-python3.12@sha256:d060a79d6763fa7b47a6ad5e4dc563d402285635c51a6cf2507eb7bfc42d4a49

COPY requirements-dbt.txt /tmp/requirements-dbt.txt
COPY requirements-airflow-cloud.txt /tmp/requirements-airflow-cloud.txt
COPY requirements-security-candidate.txt /tmp/requirements-security-candidate.txt
COPY requirements-slim-runtime.txt /tmp/requirements-slim-runtime.txt

RUN pip install --no-cache-dir \
    "apache-airflow==${AIRFLOW_VERSION}" \
    "openpyxl==3.1.5" \
    -r /tmp/requirements-dbt.txt \
    -r /tmp/requirements-airflow-cloud.txt \
    -r /tmp/requirements-security-candidate.txt \
    -r /tmp/requirements-slim-runtime.txt

# Upgrade the separate uv environment bundled with prek; preserve the tool itself.
RUN set -eu; \
    tool_env="$HOME/.local/share/uv/tools/prek"; \
    test -x "$tool_env/bin/python"; \
    uv pip install --no-cache --python "$tool_env/bin/python" "uv==0.13.4"; \
    uv pip check --python "$tool_env/bin/python"; \
    "$tool_env/bin/python" -c "from importlib.metadata import version; assert version('uv') == '0.13.4'"; \
    "$tool_env/bin/uv" --version; \
    "$tool_env/bin/uvx" --version; \
    "$tool_env/bin/prek" --version

USER root
# Target only packages with available fixes in the hosted Debian baseline.
RUN set -eu; \
    apt-get update; \
    packages=""; \
    for pkg in libbrotli1 libperl5.36 perl perl-base perl-modules-5.36 apt bsdutils libapt-pkg6.0 libblkid1 libc-bin libexpat1 libmount1 libpam-modules libpcre2-8-0 libsmartcols1 libssh2-1 libssl3 libuuid1 libzstd1 locales mount openssl util-linux zlib1g login passwd rsync; do \
        if dpkg-query -W -f='${Status}' "$pkg" 2>/dev/null | grep -qx 'install ok installed'; then \
            packages="$packages $pkg"; \
        fi; \
    done; \
    if [ -n "$packages" ]; then apt-get install -y --no-install-recommends --only-upgrade $packages; fi; \
    rm -rf /var/lib/apt/lists/*
# Candidate runtime has no DAG-level Docker CLI use; remove only the CLI package.
# Fail closed if apt proposes any other package removal or installation.
RUN set -eu; \
    test "$(dpkg-query -S /usr/bin/docker)" = 'docker-ce-cli: /usr/bin/docker'; \
    plan="$(LC_ALL=C apt-get -s remove docker-ce-cli)"; \
    printf '%s\n' "$plan"; \
    test "$(printf '%s\n' "$plan" | awk '$1 == "Remv" {print $2}')" = docker-ce-cli; \
    test -z "$(printf '%s\n' "$plan" | awk '$1 == "Inst" || $1 == "Conf" {print $2}')"; \
    apt-get remove -y docker-ce-cli; \
    test ! -e /usr/bin/docker; \
    if command -v docker >/dev/null 2>&1; then exit 1; fi

RUN mkdir -p /opt/airflow/auth \
    && chown airflow:root /opt/airflow/auth \
    && chmod 0775 /opt/airflow/auth
USER airflow

ENV PYTHONPATH=/opt/airflow/src

COPY --chown=airflow:root src /opt/airflow/src
COPY --chown=airflow:root airflow/dags /opt/airflow/dags
COPY --chown=airflow:root dbt /opt/airflow/dbt
COPY --chown=airflow:root scripts /opt/airflow/scripts
COPY --chown=airflow:root database /opt/airflow/database
