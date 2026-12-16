# P08 Snowflake/filelock compatible pair candidate (not release authorized)

Linux header attempt d5ab7d6 failed because DHI 6.12.121 remains preferred at APT priority 999, while Debian 6.12.122-1 is priority 500. Preserve the hardened repository policy; use last runtime-passing cd39783 (122 HIGH / 3 CRITICAL). PyPI version metadata confirms Snowflake Connector 4.8.1 requires filelock>=3.12,<5, so test filelock 4.2.1 rather than conflicting with Snowflake 4.7.1. Both target distributions were non-yanked in exact release metadata. Keep boto3, dbt, LiteLLM and every other pin unchanged. Run pip check, exact version assertions, offline Snowflake import and filelock acquire/release, original full runtime CI and unchanged strict Trivy gate. No live Snowflake access or claim of live cloud validation. No removal/suppression of SBOM findings, no risk acceptance. Third-party advisory coverage and three OS CRITICAL remain open pending evidence. Main, PR #1, Dockerfile and release workflow unchanged.

Sources:
- https://pypi.org/pypi/snowflake-connector-python/4.8.1/json
- https://pypi.org/pypi/filelock/4.2.1/json
