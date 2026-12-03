# Portfolio P08 — evidence review, 2026-12-03

AI-assisted public repository review at owner's request. Reviewed source commit [8ca7537](https://github.com/bodinkc30-Pete/airflow-dbt-ecommerce-data-platform/commit/8ca7537ee9f4b39d399c97a70d1304b7cb7e57a9). Workstation offline; no new local Docker, Airflow or AWS execution. Only public synthetic evidence inspected.

## Verified hosted CI
[Run 35309791665](https://github.com/bodinkc30-Pete/airflow-dbt-ecommerce-data-platform/actions/runs/35309791665), completed 2026-09-18, SUCCESS, 3/3 jobs.
- [Quality Gate](https://github.com/bodinkc30-Pete/airflow-dbt-ecommerce-data-platform/actions/runs/35309791665/job/105489298288): actual log `370 passed in 1.99s`; compile, Ruff, repository guard and static deployment validation passed.
- [PostgreSQL + dbt Integration](https://github.com/bodinkc30-Pete/airflow-dbt-ecommerce-data-platform/actions/runs/35309791665/job/105489434493): all eight freshness checks PASS; dbt build log `PASS=257 WARN=0 ERROR=0 SKIP=0 ... TOTAL=257`; PostgreSQL integration log `37 passed in 2.51s`. dbt build outcomes include models and tests, not 257 unique tests.
- [Hardened Docker Runtime](https://github.com/bodinkc30-Pete/airflow-dbt-ecommerce-data-platform/actions/runs/35309791665/job/105489676000): job and smoke DAG, log capture, artifact upload and teardown steps succeeded. Historical README records a 13-task smoke run; this review verifies job/step status rather than independently extracting that task count.

## Evidence register
| Topic | Verified source / boundary |
|---|---|
| Hosted CI screenshot | [Image](images/ci-success-35298098882.svg) visually inspected; earlier successful run 35298098882, commit 5545b76, not the latest run above. |
| PostgreSQL unavailable | [Incident record](postgres_unavailable_failure_drill_part20_2_20260917.md), [GitHub document screenshot](images/postgres-recovery-drill-evidence.svg) visually inspected. Controlled unused port causes OperationalError; reconnect to normal local endpoint verifies server identity/version. No real database shutdown. |
| Lock troubleshooting | [Lock drill](postgres_lock_failure_drill_part20_2_20260917.md): two advisory-lock sessions, blocker detected, test timing assumption corrected, released only injected lock, post-drill 0 advisory-lock rows. |
| Infrastructure recovery | Same unavailable-drill record, 2026-09-18: Docker API unavailable and WSL stopped; Docker relaunched, services healthy, regression 37 and 370 passed. No application code change for infra outage. |
| Data pipeline / SQL | [Airflow architecture](../architecture/production_airflow_part10.md), [dbt models](../../dbt/models/marts), [warehouse ERD](../architecture/warehouse_erd.md), [PostgreSQL diagnostics](../../sql/operations/postgres_diagnostics.sql). |
| AWS reference | [Infrastructure record](cloud_infrastructure_part17_20260910.md). Historical real-provider plan, 70 to add, 0 change, 0 destroy; no apply; no live ECS/RDS/ALB workload. |

## Operational scenario
Historical 17–18 September 2026 controlled portfolio labs; individual operator identity not independently authenticated. Diagnose dependency failure through timeout/OperationalError, verify normal database connection before declaring recovery. Lock incident requires observing blocker vs blocked PID and releasing only controlled lock. Distinguish infrastructure outage from bad data and avoid rewriting successful raw-ingestion audit when downstream dbt fails.

## Candidate exercise (not assessed)
Use public synthetic demo. Explain Airflow DAG dependencies, idempotent ingestion, source freshness vs data-quality test, blocking vs warning tests, PostgreSQL locking, monitoring and recovery. Write SQL to inspect blockers, reproduce one controlled failure, explain RCA, and capture actual output. No private data, no production database shutdown, no score awarded.

## Open gates
Fresh local runtime, direct Airflow/SQL-client captures, third existing language-composition PNG review, independent candidate execution, and any live cloud deployment remain pending. This review is not proof of employer production experience.

## Fresh hosted CI follow-up — 2026-12-03

[Run 47082603496](https://github.com/bodinkc30-Pete/airflow-dbt-ecommerce-data-platform/actions/runs/47082603496), commit `77b14295e8872e06a7ff648bad4c43db3983ad3a`: 3/3 jobs successful. Quality Gate log: 370 passed, 1 warning in 1.60s. PostgreSQL integration: 37 passed in 2.26s. All eight freshness checks passed; dbt build 257 successful outcomes, zero warnings/errors. The Docker job passed its smoke DAG and cleanup steps. No AWS deployment.

### Maintenance correction
The warning was Pandas4Warning for DataFrame.reset_index(inplace=True) in the two-level product-master extraction adapter (existing synthetic test). Replace the deprecated in-place call with its returned DataFrame and add an index assertion to the existing regression. This preserves the existing schema, record values and zero-based index. New commit requires its own hosted CI result; the preceding run is not evidence that the patch passed.
