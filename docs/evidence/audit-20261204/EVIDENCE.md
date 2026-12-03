# P08 — Evidence audit, 4 December 2026

## What, why, who, where, when and how

- **What:** Hosted PostgreSQL/dbt integration, freshness and model reconciliation.
- **Why:** let technical reviewers verify the data-engineering behavior rather than relying on a skill list.
- **Who:** evidence collected and documented with AI assistance at the repository owner's request. No independent candidate assessment is asserted.
- **Where:** existing GitHub-hosted CI; screenshots captured from a clean browser session on the owner's Windows workstation.
- **When:** source run and timestamps are linked below; evidence collection UTC: 2026-12-03T17:29:00+00:00.
- **How:** opened the original public Actions run page, captured its actual UI, verified run ID and source commit in the page, and selected relevant actual job-log excerpts. No fresh runtime or cloud deployment was triggered by the collection itself.

## Result

Hosted dbt build reports 257 successful outcomes with no WARN/ERROR/SKIP; PostgreSQL integration reports 37 passed. The same workflow includes a successful hardened Docker runtime job, not a current local scheduler.

- [Original workflow run 47110623872](https://github.com/bodinkc30-Pete/airflow-dbt-ecommerce-data-platform/actions/runs/47110623872)
- [Original job 144268569907](https://github.com/bodinkc30-Pete/airflow-dbt-ecommerce-data-platform/actions/runs/47110623872/job/144268569907)
- Tested source commit: d79eb599218c2dab96b009fe6948f926aa4712be.
- Repository HEAD at evidence collection: d79eb599218c2dab96b009fe6948f926aa4712be. A subsequent evidence-only commit is not the source commit of the pictured run.

## Direct screenshot — actual GitHub Actions UI

![Direct GitHub Actions run screenshot](ci-direct.png)

The capture shows the actual public workflow overview, not a reconstructed UI. Workflow success is not proof that every possible production failure was tested.

## Selected execution output — browser log viewer

![Browser capture of selected actual execution output](execution-log-view.png)

[Selected timestamped execution log](selected-execution-log.txt). Only relevant public-safe log excerpts were retained; the complete log remains on the original CI job. P02's long E2E JSON is parsed to selected fields for readability. This is not a direct application or terminal screenshot.

## Scope and remaining evidence gaps

Hosted real PostgreSQL and dbt build; separate Docker smoke job in same workflow. Not a continuously running local scheduler.

**Next evidence:** Direct Airflow UI/DAG/task screenshots and fresh local Docker integration; production scheduler and external alerting.

Existing architecture diagrams and historical evidence remain unchanged. This audit does not certify production readiness or the candidate's independent competence. No private business data, raw customer files, credentials or new cloud resources were used.

## Integrity

| File | SHA-256 |
|---|---|
| ci-direct.png | 6c641d26261a350567ce8988faa10ebe40ebdce213a28d6c67b898e7ee36df7b |
| execution-log-view.png | 80dce775ce70a29c73e9c5e14c1d5e173211bf6a68b336501a9cb288c898aa86 |
| selected-execution-log.txt | 400bfd34be8f0e210d6f21c438022f743b57ab958a8d695cf46212ce7f5d5f4b |
