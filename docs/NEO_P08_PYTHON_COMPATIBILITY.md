# P08 Python compatibility candidate (not release authorized)

Previous candidate 62d88fd failed Docker dependency resolution, run 49804472612. dbt-core 1.12.0 requires sqlparse>=0.5.5,<0.6.0. Restore sqlparse 0.5.5 explicitly, leaving its three reported HIGH entries open. Retain filelock 4.2.1 and LiteLLM 1.100.4 for compatibility testing. No --no-deps, scan bypass, suppression, or dbt change. Full hosted CI and strict scan required. Existing Debian CRITICAL findings remain unresolved. No main/PR #1 change, registry push or release authorization.
