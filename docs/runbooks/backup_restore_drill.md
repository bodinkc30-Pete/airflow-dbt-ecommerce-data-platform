# Isolated PostgreSQL backup and restore runbook

Scope: disposable synthetic local cluster; never run against an existing business database.

1. Install PostgreSQL server and client tools, including pg_stat_statements.
2. Use the locked Python 3.12 environment and run scripts/run_engineering_backup_restore.py with --pg-bin pointing to the PostgreSQL bin directory.
3. Record the emitted run ID. The drill initializes a temporary loopback-only SCRAM-authenticated cluster and applies the original schema migrations.
4. Inspect the BACKUP event and archive SHA-256. Restore into a separate database using pg_restore with exit-on-error and a single transaction.
5. Reapply database-level ACLs, check ordered synthetic sales hashes and totals, and verify the source is unchanged.
6. Validate reader permission: mart read allowed; raw read, audit read and mart write denied with SQLSTATE 42501.
7. Confirm RESTORE_VERIFIED and CLEANUP. The archive and cluster are temporary, not a retained production backup.

Troubleshooting: the first Windows control process timed out even though PostgreSQL reported ready. The isolated process was stopped and removed. Redirecting pg_ctl output to a file prevented inherited capture pipes from blocking completion.

Limitations: same-cluster roles are reused; global roles and tablespaces are not recovered into another cluster. Three synthetic sales are reconciled, not all business records. No PITR, retention, encryption-at-rest or production recovery SLA claim.
