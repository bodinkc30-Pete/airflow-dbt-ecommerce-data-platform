# P08 SBOM provenance and third-party coverage review (diagnostic only)

The strict scanner JSON audit 49840672966 reconciles 204/204 installed OS packages when Debian epoch and release are included. 196 official and eight third-party packages: seven MariaDB/MySQL packages, one Microsoft ODBC driver. Trivy documentation describes third-party advisory limitations. Vendor advisory review remains open; do not assume no vulnerabilities. The setuptools 70.3.0 entry is SBOM-derived with no file path; active setuptools is 84.2.1. Compare exact upstream and rebuilt candidate layer membership and inspect final metadata, bounded archives and SBOM candidates in read-only network-isolated containers. Do not modify or remove SBOMs, package metadata, dependencies, or scanner policy. An absent file is not sufficient to waive a finding. No main, PR #1, application, existing CI or release workflow change. No release authorization.

Sources:
- https://www.trivy.dev/docs/dev/guide/scanner/vulnerability/
- https://mariadb.com/docs/server/security/cve
- https://learn.microsoft.com/en-us/sql/connect/odbc/linux-mac/release-notes-odbc-sql-server-linux-mac
