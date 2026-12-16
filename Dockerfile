FROM apache/airflow:slim-3.3.0-python3.12@sha256:6bdbf2e7bf07ebc793f39f4066ebff80b9fa7bac16b44ef6cf60987523f7c8f0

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

USER root
# Target only packages with available fixes in the hosted Debian baseline.
RUN set -eu; \
    apt-get update; \
    packages=""; \
    for pkg in libbrotli1 libperl5.36 perl perl-base perl-modules-5.36; do \
        if dpkg-query -W -f='${Status}' "$pkg" 2>/dev/null | grep -qx 'install ok installed'; then \
            packages="$packages $pkg"; \
        fi; \
    done; \
    if [ -n "$packages" ]; then apt-get install -y --no-install-recommends --only-upgrade $packages; fi; \
    rm -rf /var/lib/apt/lists/*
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
