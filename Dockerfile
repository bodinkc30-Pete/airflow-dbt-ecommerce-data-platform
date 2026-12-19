FROM apache/airflow:slim-3.4.1-python3.12@sha256:905da62be50f8121ff4ee61efd567bf196ac575dd86f5fce487fdb53ef06f4f8

RUN set -eu; . /etc/os-release; cat /etc/os-release; test "$ID" = dhi; test "$ID_LIKE" = debian; test "$VERSION_ID" = 13; test "$VERSION_CODENAME" = trixie; python --version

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

# Preserve and patch bundled prek environment if it exists in the new upstream image.
RUN set -eu; \
    tool_env="$HOME/.local/share/uv/tools/prek"; \
    if [ -e "$tool_env" ]; then \
        test -x "$tool_env/bin/python"; \
        uv pip install --no-cache --python "$tool_env/bin/python" "uv==0.13.4"; \
        uv pip check --python "$tool_env/bin/python"; \
        "$tool_env/bin/python" -c "from importlib.metadata import version; assert version('uv') == '0.13.4'"; \
        "$tool_env/bin/uv" --version; \
        "$tool_env/bin/uvx" --version; \
        "$tool_env/bin/prek" --version; \
    else \
        if command -v prek >/dev/null 2>&1; then exit 1; fi; \
        echo "Bundled prek tool environment absent in upstream base"; \
    fi

USER root
# Upgrade retained installed-only package targets from the new base's own Debian repositories.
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
# DHI relocates Docker CLI; validate the installed package before removal.
RUN set -eu; \
    cli="$(command -v docker)"; \
    test "$cli" = /usr/python/bin/docker; \
    test -f "$cli"; \
    test "$(dpkg-query -W -f='${Status}' docker-ce-cli)" = 'install ok installed'; \
    dpkg-query -L docker-ce-cli | grep -Ex '/usr/(python/)?bin/docker'; \
    plan="$(LC_ALL=C apt-get -s remove docker-ce-cli)"; \
    printf '%s\n' "$plan"; \
    test "$(printf '%s\n' "$plan" | awk '$1 == "Remv" {print $2}')" = docker-ce-cli; \
    test -z "$(printf '%s\n' "$plan" | awk '$1 == "Inst" || $1 == "Conf" {print $2}')"; \
    apt-get remove -y docker-ce-cli; \
    test ! -e /usr/bin/docker; \
    test ! -e /usr/python/bin/docker; \
    if command -v docker >/dev/null 2>&1; then exit 1; fi

# Candidate excludes SSH transports; remove only openssh-client after an exact apt plan.
RUN set -eu; \
    test "$(dpkg-query -W -f='${Status}' openssh-client)" = 'install ok installed'; \
    plan="$(LC_ALL=C apt-get -s remove openssh-client)"; \
    printf '%s\n' "$plan"; \
    test "$(printf '%s\n' "$plan" | awk '$1 == "Remv" {print $2}')" = openssh-client; \
    test -z "$(printf '%s\n' "$plan" | awk '$1 == "Inst" || $1 == "Conf" {print $2}')"; \
    apt-get remove -y openssh-client; \
    for cmd in ssh scp sftp; do if command -v "$cmd" >/dev/null 2>&1; then exit 1; fi; done; \
    git --version; \
    rsync --version

# DSA-6716-1: upgrade only the audited DHI Linux userspace headers.
# Keep the configured repositories, held development packages and strict scan intact.
RUN set -eu; \
    test "$(dpkg-query -W -f='${Status}' linux-libc-dev)" = 'install ok installed'; \
    before="$(dpkg-query -W -f='${Version}' linux-libc-dev)"; \
    expected='6.12.122-1+deb13u0+dhi0'; \
    dpkg --compare-versions "$expected" ge 6.12.122-1; \
    apt-get update; \
    apt-cache policy linux-libc-dev; \
    target="$(LC_ALL=C apt-cache policy linux-libc-dev | awk '$1 == "Candidate:" {print $2}')"; \
    test "$target" = "$expected"; \
    if [ "$before" != "$expected" ]; then \
        dpkg --compare-versions "$target" gt "$before"; \
        plan="$(LC_ALL=C apt-get -s install --no-install-recommends --only-upgrade "linux-libc-dev=$target")"; \
        printf '%s\n' "$plan"; \
        test "$(printf '%s\n' "$plan" | awk '$1 == "Inst" {print $2}')" = linux-libc-dev; \
        test -z "$(printf '%s\n' "$plan" | awk '$1 == "Remv" {print $2}')"; \
        test "$(printf '%s\n' "$plan" | awk '$1 == "Conf" {print $2}')" = linux-libc-dev; \
        apt-get install -y --no-install-recommends --only-upgrade "linux-libc-dev=$target"; \
    fi; \
    test "$(dpkg-query -W -f='${Version}' linux-libc-dev)" = "$expected"; \
    apt-get check; \
    test -r /usr/include/linux/version.h; \
    test -r /usr/include/linux/types.h; \
    rm -rf /var/lib/apt/lists/*

# CVE-2026-150135: upgrade only the audited DHI sudo package.
# Do not change sudoers policy or the existing sudo executable permission bits.
RUN set -eu; \
    test "$(dpkg-query -W -f='${Status}' sudo)" = 'install ok installed'; \
    before="$(dpkg-query -W -f='${Version}' sudo)"; \
    expected='1.9.16p2-3+deb13u5+dhi2'; \
    before_mode="$(stat -c '%a:%u:%g' /usr/bin/sudo)"; \
    sudoers_before="$(sha256sum /etc/sudoers)"; \
    sudoers_mode_before="$(stat -c '%a:%u:%g' /etc/sudoers)"; \
    sudoers_d_before="$(if [ -d /etc/sudoers.d ]; then find /etc/sudoers.d -type f -exec sha256sum {} + | sort; fi)"; \
    sudoers_d_modes_before="$(if [ -d /etc/sudoers.d ]; then find /etc/sudoers.d -printf '%y %m %u %g %p %l\n' | sort; fi)"; \
    apt-get update; \
    apt-cache policy sudo; \
    target="$(LC_ALL=C apt-cache policy sudo | awk '$1 == "Candidate:" {print $2}')"; \
    test "$target" = "$expected"; \
    if [ "$before" != "$expected" ]; then \
        dpkg --compare-versions "$target" gt "$before"; \
        plan="$(LC_ALL=C apt-get -s install --no-install-recommends --only-upgrade "sudo=$target")"; \
        printf '%s\n' "$plan"; \
        test "$(printf '%s\n' "$plan" | awk '$1 == "Inst" {print $2}')" = sudo; \
        test -z "$(printf '%s\n' "$plan" | awk '$1 == "Remv" {print $2}')"; \
        test "$(printf '%s\n' "$plan" | awk '$1 == "Conf" {print $2}')" = sudo; \
        apt-get install -y --no-install-recommends --only-upgrade "sudo=$target"; \
    fi; \
    test "$(dpkg-query -W -f='${Version}' sudo)" = "$expected"; \
    test "$(stat -c '%a:%u:%g' /usr/bin/sudo)" = "$before_mode"; \
    test "$(sha256sum /etc/sudoers)" = "$sudoers_before"; \
    test "$(stat -c '%a:%u:%g' /etc/sudoers)" = "$sudoers_mode_before"; \
    test "$(if [ -d /etc/sudoers.d ]; then find /etc/sudoers.d -type f -exec sha256sum {} + | sort; fi)" = "$sudoers_d_before"; \
    test "$(if [ -d /etc/sudoers.d ]; then find /etc/sudoers.d -printf '%y %m %u %g %p %l\n' | sort; fi)" = "$sudoers_d_modes_before"; \
    apt-get check; \
    visudo -c; \
    rm -rf /var/lib/apt/lists/*

# DHI curl advisory backports: upgrade the audited curl/libcurl pair together.
RUN set -eu; \
    expected='8.14.1-2+deb13u7+dhi4'; \
    prior='8.14.1-2+deb13u7+dhi2'; \
    apt-get update; \
    for pkg in curl libcurl4t64; do \
        test "$(dpkg-query -W -f='${Status}' "$pkg")" = 'install ok installed'; \
        test "$(dpkg-query -W -f='${Version}' "$pkg")" = "$prior"; \
        apt-cache policy "$pkg"; \
        target="$(LC_ALL=C apt-cache policy "$pkg" | awk '$1 == "Candidate:" {print $2}')"; \
        test "$target" = "$expected"; \
        dpkg --compare-versions "$target" gt "$prior"; \
    done; \
    allowed="$(printf '%s\n' curl libcurl4t64 | sort)"; \
    plan="$(LC_ALL=C apt-get -s install --no-install-recommends --only-upgrade "curl=$expected" "libcurl4t64=$expected")"; \
    printf '%s\n' "$plan"; \
    test "$(printf '%s\n' "$plan" | awk '$1 == "Inst" {print $2}' | sort)" = "$allowed"; \
    test "$(printf '%s\n' "$plan" | awk '$1 == "Conf" {print $2}' | sort)" = "$allowed"; \
    test -z "$(printf '%s\n' "$plan" | awk '$1 == "Remv" || $1 == "Purg" {print $2}')"; \
    apt-get install -y --no-install-recommends --only-upgrade "curl=$expected" "libcurl4t64=$expected"; \
    for pkg in curl libcurl4t64; do test "$(dpkg-query -W -f='${Version}' "$pkg")" = "$expected"; done; \
    apt-get check; \
    curl --version; \
    git --version; \
    rm -rf /var/lib/apt/lists/*

# DHI wget advisory backport: upgrade only the audited installed package.
RUN set -eu; \
    expected='1.25.0-2+deb13u0+dhi3'; \
    prior='1.25.0-2+deb13u0+dhi2'; \
    test "$(dpkg-query -W -f='${Status}' wget)" = 'install ok installed'; \
    test "$(dpkg-query -W -f='${Version}' wget)" = "$prior"; \
    apt-get update; \
    apt-cache policy wget; \
    target="$(LC_ALL=C apt-cache policy wget | awk '$1 == "Candidate:" {print $2}')"; \
    test "$target" = "$expected"; \
    dpkg --compare-versions "$target" gt "$prior"; \
    plan="$(LC_ALL=C apt-get -s install --no-install-recommends --only-upgrade "wget=$expected")"; \
    printf '%s\n' "$plan"; \
    test "$(printf '%s\n' "$plan" | awk '$1 == "Inst" {print $2}')" = wget; \
    test "$(printf '%s\n' "$plan" | awk '$1 == "Conf" {print $2}')" = wget; \
    test -z "$(printf '%s\n' "$plan" | awk '$1 == "Remv" || $1 == "Purg" {print $2}')"; \
    apt-get install -y --no-install-recommends --only-upgrade "wget=$expected"; \
    test "$(dpkg-query -W -f='${Version}' wget)" = "$expected"; \
    apt-get check; \
    wget --version; \
    rm -rf /var/lib/apt/lists/*

# NEO P08 targeted DHI update: six preflight-audited installed packages.
# Fail closed on repository/version/plan drift and any unapproved inventory change.
RUN set -eu; \
    export LC_ALL=C; \
    packages='libattr1 libsasl2-2 libsasl2-modules libsasl2-modules-db sasl2-bin libxslt1.1'; \
    case_versions() { \
        case "$1" in \
            libattr1) source=attr; old='1:2.5.2-3+deb13u0+dhi1'; new='1:2.5.2-3+deb13u0+dhi2' ;; \
            libsasl2-2|libsasl2-modules|libsasl2-modules-db|sasl2-bin) source=cyrus-sasl2; old='2.1.28+dfsg1-9+deb13u0+dhi2'; new='2.1.28+dfsg1-9+deb13u0+dhi3' ;; \
            libxslt1.1) source=libxslt; old='1.1.35-1.2+deb13u3+dhi2'; new='1.1.35-1.2+deb13u3+dhi3' ;; \
            *) return 1 ;; \
        esac; \
    }; \
    audit="$(mktemp -d)"; \
    trap 'rm -rf "$audit"' EXIT; \
    inventory() { \
        dpkg-query -W -f='${binary:Package}\t${Version}\t${Architecture}\t${Status}\t${source:Package}\t${source:Version}\n' > "$audit/raw"; \
        awk -F '\t' -v OFS='\t' -v targets="$packages" 'BEGIN {n=split(targets, a, " "); for(i=1;i<=n;i++) allow[a[i]]=1} {split($1,p,":"); if(p[1] in allow) {$2="<audited-version>"; $6="<audited-source-version>"}; print}' "$audit/raw" > "$audit/normal"; \
        sort "$audit/normal"; \
    }; \
    inventory > "$audit/before"; \
    apt-mark showhold > "$audit/held-raw"; \
    sort "$audit/held-raw" > "$audit/held-before"; \
    apt-get update; \
    set --; \
    for pkg in $packages; do \
        case_versions "$pkg"; \
        test "$(dpkg-query -W -f='${Status}' "$pkg")" = 'install ok installed'; \
        test "$(dpkg-query -W -f='${Version}' "$pkg")" = "$old"; \
        test "$(dpkg-query -W -f='${source:Package}' "$pkg")" = "$source"; \
        test "$(dpkg-query -W -f='${source:Version}' "$pkg")" = "$old"; \
        dpkg --compare-versions "$new" gt "$old"; \
        apt-cache policy "$pkg"; \
        policy="$(apt-cache policy "$pkg")"; \
        target="$(printf '%s\n' "$policy" | awk '$1 == "Candidate:" {print $2}')"; \
        test "$target" = "$new"; \
        apt-cache show "$pkg=$target" | grep -E '^(Package|Version|Source|Architecture|SHA256):'; \
        set -- "$@" "$pkg=$target"; \
    done; \
    allowed="$(printf '%s\n' $packages | sort)"; \
    plan="$(apt-get -s install --no-install-recommends --only-upgrade "$@")"; \
    printf '%s\n' "$plan"; \
    test "$(printf '%s\n' "$plan" | awk '$1 == "Inst" {print $2}' | sort)" = "$allowed"; \
    test "$(printf '%s\n' "$plan" | awk '$1 == "Conf" {print $2}' | sort)" = "$allowed"; \
    test -z "$(printf '%s\n' "$plan" | awk '$1 == "Remv" || $1 == "Purg" {print $2}')"; \
    apt-get install -y --no-install-recommends --only-upgrade "$@"; \
    for pkg in $packages; do \
        case_versions "$pkg"; \
        test "$(dpkg-query -W -f='${Version}' "$pkg")" = "$new"; \
        test "$(dpkg-query -W -f='${source:Version}' "$pkg")" = "$new"; \
        test "$(dpkg-query -W -f='${source:Package}' "$pkg")" = "$source"; \
        test "$(dpkg-query -W -f='${Status}' "$pkg")" = 'install ok installed'; \
        printf 'Audited package %s: %s -> %s\n' "$pkg" "$old" "$new"; \
    done; \
    inventory > "$audit/after"; \
    cmp "$audit/before" "$audit/after"; \
    apt-mark showhold > "$audit/held-raw"; \
    sort "$audit/held-raw" > "$audit/held-after"; \
    cmp "$audit/held-before" "$audit/held-after"; \
    apt-get check; \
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
