# P08 targeted DHI package evidence — diagnostic only

## libattr1 isolated result (19 December 2026)

- Source application and previous targeted preflight: `4efa5dd1dc9529260a790427405e6eafda6ad899` / [Run 50110021257](https://github.com/bodinkc30-Pete/airflow-dbt-ecommerce-data-platform/actions/runs/50110021257).
- Isolated experiment commit: [9ed882c](https://github.com/bodinkc30-Pete/airflow-dbt-ecommerce-data-platform/commit/9ed882cfda2af531eaa53a79cee37fd4f7d1b7b1); [Run 50487146106](https://github.com/bodinkc30-Pete/airflow-dbt-ecommerce-data-platform/actions/runs/50487146106), job 155781548900.
- Installed `libattr1` only: `1:2.5.2-3+deb13u0+dhi1` → `1:2.5.2-3+deb13u0+dhi2`. Package delta, held packages, Python inventory, original layer lineage, Config field hashes, non-root synthetic xattr, library load, application imports and pip consistency all passed. getfattr/setfattr absent in both images; vulnerability-specific exploit reproduction was not performed.
- [DHI-swzr-ifv6-yvjw-hdry / CVE-2026-54371](https://osv.dev/vulnerability/DHI-swzr-ifv6-yvjw-hdry) lists the latter fixed source-package version; this is vendor-version evidence, not proof that a reachable exploit was reproduced, blocked, or that the application is safe.
- Frozen Trivy DB comparison: both before/after HIGH 126, CRITICAL 2, total 128; both exit 1. Strict security gate FAILED. No differences in overall counts; finding-level equivalence not established.
- Artifact `neo-p08-libattr1-isolated`, ID 17309736262, SHA-256 `9821937c86fda87499b5f8583bffeeb9e11402394b9d479609eac8f45b6a961a`, expires 26 December 2026 UTC. Evidence is the actual hosted job log and artifact metadata; this note does not claim to have downloaded or independently verified the archive bytes.
- Full PostgreSQL/dbt/Airflow DAG regression and a system-specific production security acceptance were not performed in this diagnostic. No main, application Dockerfile, or release workflow modification; no image pushed or deployed. Rollback: discard the isolated branch candidate; no production state was changed.

## Next isolated experiment

Cyrus SASL source-package group: `libsasl2-2`, `libsasl2-modules`, `libsasl2-modules-db`, `sasl2-bin`.
Preflight confirms prior `2.1.28+dfsg1-9+deb13u0+dhi2`, candidate `2.1.28+dfsg1-9+deb13u0+dhi3`; apt simulation proposed exactly four upgrades and no new installs/removals. [DHI-lj4q-xsdz-xu4u-q3j6 / CVE-2026-107161](https://osv.dev/vulnerability/DHI-lj4q-xsdz-xu4u-q3j6) specifies this fixed version. Test from unchanged application baseline, not the patched libattr image. Check exact version delta, runtime controls, frozen Trivy DB with finding-level delta and targeted independent OSV positive control. No release authorization; strict gate remains intact.

## Cyrus SASL isolated result (19 December 2026)

- [Commit ccf1f99](https://github.com/bodinkc30-Pete/airflow-dbt-ecommerce-data-platform/commit/ccf1f9970f27ad9cc022ea3c9eb43e5e728de002); [Run 50495631194](https://github.com/bodinkc30-Pete/airflow-dbt-ecommerce-data-platform/actions/runs/50495631194), job 155807655776; completed with overall failure ONLY at the strict Trivy threshold.
- Exact four-package version delta from `2.1.28+dfsg1-9+deb13u0+dhi2` to `2.1.28+dfsg1-9+deb13u0+dhi3`; no unintended package changes, held/package inventories and original image layer lineage/config hashes verified.
- Application imports, non-root system SASL/DIGEST-MD5 plugin load, offline client plugin listing, and pip check passed before and after. No authentic external connection, exploit reproduction, or full application integration regression.
- Same frozen Trivy database: before and after HIGH 126 / CRITICAL 2 / total 128; both exit 1. No added or removed normalized finding keys under the implemented key comparison; zero targeted CVE matches both before and after.
- OSV query for exact DHI `cyrus-sasl2` source package at 2026-12-19T13:58:19.789937Z returned `DHI-lj4q-xsdz-xu4u-q3j6` before, no IDs after, positive control true, target_absent_after true. Supports a targeted vendor-backed clearance, not an all-vulnerabilities or production-clearance claim.
- Artifact `neo-p08-cyrus-sasl-isolated`, ID 17312668552, SHA-256 `6a66fcdbe159968996e7a8fa7905f52a8f29c410d0ea8a24ce23934f04b85077`, expires 26 December 2026 UTC. Log and metadata inspected; downloaded archive bytes not independently verified.
- Decision: retain the isolated evidence, keep release blocked, proceed with the remaining independently isolated package.

## Next isolated experiment: libxslt

Preflight [Run 50110021257](https://github.com/bodinkc30-Pete/airflow-dbt-ecommerce-data-platform/actions/runs/50110021257) confirms exactly one installed `libxslt1.1` upgrade from `1.1.35-1.2+deb13u3+dhi2` to `1.1.35-1.2+deb13u3+dhi3`. [DHI-xlqx-kxcx-3k2t-eusx / CVE-2025-11731](https://osv.dev/vulnerability/DHI-xlqx-kxcx-3k2t-eusx) lists the fixed version. Separate [DHI-qx2x-6ftx-n2va-hi7x / CVE-2015-9019](https://osv.dev/vulnerability/DHI-qx2x-6ftx-n2va-hi7x) still lists the candidate among affected versions. Do not conflate the two records; preserve residual advisory evidence.
- Same application baseline, independent single-package image derivative; exact dependency delta, system libxslt/EXSLT legitimate synthetic transformations, unchanged runtime configuration, frozen Trivy DB plus targeted OSV positive control and residual-ID check. Local system-library control produced 42 and 0; this is not hosted candidate evidence.
- No Main, deployment, release workflow or security threshold changes. Full application integration regression remains pending.


## libxslt isolated result (19 December 2026)

- [Commit 27e113c](https://github.com/bodinkc30-Pete/airflow-dbt-ecommerce-data-platform/commit/27e113cb5e06f6c94c02435a0189163c652decc1); [Run 50496446128](https://github.com/bodinkc30-Pete/airflow-dbt-ecommerce-data-platform/actions/runs/50496446128), job 155810116811; completed with failure ONLY at the strict Trivy threshold.
- Exact one-package upgrade to the audited version, unchanged other package inventory, held packages, Python inventory, original layer lineage and configuration hashes; all verification steps passed.
- Non-root system EXSLT transforms for synthetic populated and empty orders returned 42 and 0 before and after; application imports and pip check both passed. No exploit or live production workload was tested.
- Same frozen Trivy database: before and after HIGH 126 / CRITICAL 2 / total 128; exit 1 both scans. No added or removed normalized finding keys. The scan only covers HIGH and CRITICAL; it cannot establish clearance of the targeted LOW advisory.
- Independent OSV exact source-version query: positive control true; DHI-xlqx-kxcx-3k2t-eusx absent after; DHI-qx2x-6ftx-n2va-hi7x remains present after. Live OSV queries are not a frozen scanner database.
- Artifact ID 17312947455, SHA-256 c46359db11a27fe9885b14421a04b7c4663ebfa1a5d8d115bfc2172170943f60, expires 26 December 2026 UTC. Archive metadata and job log inspected, not independently downloaded or hash-verified.

## Combined candidate — awaiting hosted regression

Branch `upgrade/neo-p08-targeted-combined`; base `27e113cb5e06f6c94c02435a0189163c652decc1`. The three isolated experiments support attempting exactly six audited package upgrades together. They do not establish production acceptance.

Dockerfile: appended one package update layer at the existing root phase; unchanged pinned base and original application code. The layer enforces installed/source status, exact prior/candidate source and binary versions, strictly bounded simulated Inst/Conf set, no removals, invariant normalized whole-system package inventory, unchanged held packages, and apt check. Version or dependency drift fails the build. No broad upgrades or repository modifications.

Dedicated branch-only combined workflow reuses the existing CI quality, database/dbt, backup/restore, failure, hardened stack and Airflow smoke steps, plus prior security runtime checks and all three legitimate package controls. It uses pinned Trivy v0.70.0, strict HIGH/CRITICAL with unfixed findings included and no ignores, explicit nonzero gate, and captures residual critical IDs/versions. This is a new database snapshot, not a same-database comparison to the isolated scans. Central QA requires all four jobs; failure or skipped job will not be accepted. Original CI/security workflows and Main stay unchanged.

Local validation: YAML job graph, Dockerfile shell syntax, 47 workflow shell blocks and 9 Python heredocs passed; no local Docker build or hosted combined result yet. The branch-only diagnostic workflow does not alter branch protection or authorize merge/deploy. Discard this branch to roll back; existing branch and production state remain untouched. If the strict gate fails, review residual critical findings before widening work.


## Combined candidate hosted result — 19 December 2026

- Candidate commit b7b3db054a917ce8e634f0aa4afa1538d6f4a057, [Run 50497103903](https://github.com/bodinkc30-Pete/airflow-dbt-ecommerce-data-platform/actions/runs/50497103903). Quality Gate PASS (377 unit/static tests, Ruff, public repository guard, deployment static validation). PostgreSQL + dbt Integration PASS (37 integration/failure tests, dbt 257 PASS and zero WARN/ERROR/SKIP, backup/restore drill and source freshness passed). Hardened Docker Runtime PASS, deployment validation passed, Airflow smoke run ci_smoke_20261219T141544Z with 13 successful tasks, stack teardown completed. Synthetic CI services only.
- Disposable security image builds, all six exact package versions/source checks, legitimate runtime controls and prior pilot checks passed. Strict Trivy v0.70.0 scan on a separately downloaded database snapshot: HIGH 126 / CRITICAL 2 / total 128 / scanner exit 1. Counts match prior isolated runs; this is NOT a same-frozen-database finding delta comparison.
- Residual CRITICAL inventory from job 155812102100: CVE-2026-6653 / libxml2 / 2.12.7+dfsg+really2.9.14-2.1+deb13u3+dhi3, and CVE-2026-143060 / linux-libc-dev / 6.12.122-1+deb13u0+dhi0. Both reported affected; neither scanner entry contains a fixed version.
- Central QA job 155814340036 explicitly observed quality=success, data-integration=success, docker-deployment=success, security-scan=failure; verdict FAIL, release_authorized=false. This is a functional regression PASS plus security BLOCK, not production readiness.
- Evidence artifacts: quality-reports 17312927883 (SHA-256 08c734675729eb2f35294c0b02accee110d313b4e6385f2abaa0d67aaab9e67c); data-integration-artifacts 17313855518 (dd058893cb0a0edd0b2d9618863c052ae22cda7a1ba65d19e192ff0eaad79d3d); docker-deployment-artifacts 17312774387 (37d096c3024487b1a055c00df2c302e612eadb7483c6d4c8c583a7dd304bd7f4); neo-security-report 17313701838 (13c0a6bfb4a0a064bce6c5f48b382c2d0ff11fe0e4a94c0972cab4832a770b35); neo-ci-gate-report 17313043491 (3413ed0c182a5369d82289a3faa30724145c1e2bcb834b7a8a4dd81e55da3fa5). Security and central QA artifacts expire 26 December 2026 UTC; other artifacts expire 19 March 2027 UTC. Job logs and artifact metadata inspected; archive bytes not independently downloaded or verified.

## Residual critical triage — read-only audit planned

- [Debian CVE-2026-6653](https://security-tracker.debian.org/tracker/CVE-2026-6653) reports trixie vulnerable; [DHI-y5nt-r5vm-iv7k-k5aw](https://osv.dev/vulnerability/DHI-y5nt-r5vm-iv7k-k5aw) includes exact installed dhi3 and later listed dhi4/dhi5 among affected versions as reviewed 19 December. No verified fixed DHI Debian 13 candidate in the reviewed advisory. Do not replace distribution packages with upstream or another distribution's binary merely because their version appears fixed.
- [Debian CVE-2026-143060](https://security-tracker.debian.org/tracker/CVE-2026-143060) identifies kernel ksmbd permission evaluation; [Debian kernel team](https://kernel-team.pages.debian.net/kernel-sec/CVE-2026-143060.html) marks 6.12-trixie-security fix needed as reviewed. The scanned linux-libc-dev package is not itself proof that the runtime host kernel executes affected code; no production host assessment has been performed. Do not dismiss scanner finding or remove headers solely to reduce score.
- New separate branch upgrade/neo-p08-residual-critical-audit from combined commit: rebuild the unchanged candidate on a disposable runner, identify installed source versions and owned file scope, inspect signed same-source APT candidates, installed reverse dependencies and simulate upgrades/removals without applying any. Query live OSV against exact DHI source versions; a missing advisory match is not proof of clearance. A different candidate requires separate exact source-version/advisory review. Audit success will mean evidence capture only, not Security Gate PASS. No Main, Dockerfile, original workflow, branch protection, release, or deployment changes. Rollback: discard diagnostic branch. Local YAML and shell/Python syntax validation passed; hosted audit result pending.
