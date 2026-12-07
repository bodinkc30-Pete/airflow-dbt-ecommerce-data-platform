# P08 engineering upgrade - 7 December 2026

Baseline 3324532: 370 unit/static tests and Ruff passed. Integration and failure suites are excluded from this baseline; no fresh Docker runtime.

PostgreSQL 18.6 isolated synthetic backup/restore drill: run p08-backup-e5bd72ce1973. Applied repository schema migrations to a new loopback-only temporary cluster using SCRAM authentication. Actual pg_dump and pg_restore; 17 tables in the application schemas, three synthetic sales totaling 350.00; archive 111835 bytes. Ordered synthetic sales payload SHA-256 matched and source remained unchanged. Analytics reader allowed to read the mart; raw read, audit read and mart insert denied with SQLSTATE 42501 before and after restore. Same-cluster roles retained, database-level ACL reapplied; not full-cluster disaster recovery or a production RTO/RPO claim. Cluster removed; no cloud calls.

- [Baseline test log](before-unit.txt)
- [Ruff baseline](before-ruff.txt)
- [First attempt incident and RCA](backup-incident.txt)
- [Selected actual backup/restore event fields](backup-restore-summary.txt) (raw JSONL retained outside public tree per repository data-artifact policy)

![Before - actual log viewer](before-log-view.png)
![Backup and restore - actual log viewer](backup-restore-log-view.png)

Locked Python 3.12 host runtime: 371 unit/static tests passed, Ruff and public repository governance passed. Added workflow contract test and isolated backup drill to hosted integration job. Pilot push includes Docker smoke; Docker image dependency configuration unchanged. Hosted CI passed on 5d2588f; local Docker/Airflow native UI and publication remain pending.

![After - locked unit test log viewer](after-log-view.png)

## Hosted quality and data-integration acceptance

[Run 47827066541](https://github.com/bodinkc30-Pete/airflow-dbt-ecommerce-data-platform/actions/runs/47827066541) on 5d2588f: Quality Gate and PostgreSQL + dbt Integration passed. Downloaded five source artifacts; their SHA-256 and independently checked metrics are in [hosted integration summary](hosted-integration-summary.txt).

- pytest: 371 unit/static and 37 integration/failure tests; zero failures, errors or skips.
- dbt build: 224 tests passed and 33 executions succeeded; all eight source freshness checks passed.
- Linux PostgreSQL 18.7 isolated backup/restore drill p08-backup-e07c502b3cc3: 17 application tables, three sales totalling 350.00, same ordered sales hash as the Windows run, source unchanged, three denied reader operations before and after restore, isolated cluster removed.
- Docker/Airflow hosted smoke acceptance passed as documented below. No fresh local Airflow UI capture or production recovery claim.

## Hosted Docker and Airflow acceptance

Actual hosted run 47827066541 passed all three jobs. Docker validation succeeded; Airflow DAG ci_smoke_20261207T131146Z reached success with exactly 13 successful tasks. Stack teardown passed. See [selected actual job log](hosted-docker-summary.txt) and [native GitHub Actions screenshot](github-actions-pilot.png). This is not a fresh local Airflow Graph UI capture.

![Native GitHub Actions](github-actions-pilot.png)

## SHA-256 (committed evidence bytes)
- after-log-view.png: e46fb95e996d5b9a35cf339d15765da4572d48bf32b1a77cb304663f614ddd79
- backup-incident.txt: 552fe61c8b2d63d49c0f83408104dac651908c570314777df48dbe6f13d09b4a
- backup-restore-log-view.png: 16b47c1f0cc5216ec25061bc6afe76b48eaf2c38e5ab870590b567e404aaae23
- backup-restore-summary.txt: 48394510b323064370f7f8df3afcc68bf485f5eb367dd1cad11a3b25ca321aed
- before-log-view.png: dbd64d0689a48b0262220906ca5f378d53d76823dd904d7de1c9399b4e08a4a8
- before-ruff.txt: 82b3e6a6c090a57601d22943bd23fca9218d1031dbe5a7b754092f9a156b4f18
- before-unit.txt: 684df8a1d1bd3e54bea93b29fcce616ef744caa147696aec08dc57107ac9d047
- github-actions-pilot.png: fbdd3e52945e35a051c58fc79788636f18346213740c748650fc022f410cfb09
- hosted-docker-summary.txt: 28f27f14cc0ec2e0df3b25a5bee45aed5aa55575a0df1f7e9d7843154995e9d8
- hosted-integration-summary.txt: fffe6f5eb32f18f54a6214eb9cfb3958ff8c92a230d723a6e9cc171060a58796
- locked-unit.txt: 5badbb97ab340161b9aab7a3d3f16b0d1fb6576bc16f229d77b2fe6ebb09a51b
