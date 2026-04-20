# Future Data Migration: SQLite to PostgreSQL

## Current Context

- Current app default DB is SQLite via `backend/app/core/config.py`:
  - `sqlite+pysqlite:///./kharchaos.db`
- Current data has been created in SQLite tables.
- Local `psql` server was not running at the time this guide was written.

## Migration Goal

Move schema and data from SQLite to PostgreSQL with:

- preserved primary keys
- preserved foreign-key relationships
- no financial drift in computed totals

## Prerequisites

1. PostgreSQL server running and reachable.
2. Target database and user created.
3. `DATABASE_URL` prepared (example):
   - `postgresql+psycopg://<user>:<password>@<host>:5432/<db_name>`
4. Full backup copy of source SQLite DB.

## Recommended Migration Flow

### 1) Freeze and Back Up

1. Stop backend writes (or schedule a brief maintenance window).
2. Back up source DB file:
   - `cp kharchaos.db kharchaos.db.backup`
3. Decide one source-of-truth SQLite file if multiple exist.

### 2) Provision PostgreSQL Schema

1. Point app environment to PostgreSQL:
   - set `DATABASE_URL` to PostgreSQL connection URL.
2. Use migration tooling (Alembic) to create/apply schema in Postgres.
3. Confirm all required tables exist before data copy.

### 3) One-Time Data Migration

Migrate table data in dependency-safe order.

Suggested order:

1. `transactions`
2. `transaction_components`
3. `shared_expenses`
4. `shared_participants`
5. `reimbursement_claims`
6. `receipt_allocations`
7. `unapplied_credits`
8. `revision_logs`
9. `reporting_periods`

Rules:

- preserve `id` values
- preserve timestamps
- preserve enum/string states exactly
- preserve all `*_minor` integer values without conversion

### 4) Sequence Reset (Postgres)

After inserting explicit IDs, reset serial sequences so future inserts do not collide.

For each table with integer PKs, run `setval(...)` against max ID.

### 5) Validation Before Cutover

Run these checks in both SQLite and Postgres and compare results:

1. Row counts per table.
2. Sample record integrity (at least 10 random rows per major table).
3. Key aggregates:
   - monthly `paid_amount_minor`
   - `expected_net_expense_minor`
   - `realized_net_expense_minor`
4. Reimbursement integrity:
   - claim pending values
   - unapplied credit balances
5. Revision integrity:
   - revision count per entity for sampled transactions.

### 6) Application Cutover

1. Switch runtime `DATABASE_URL` to PostgreSQL.
2. Start backend and run smoke checks:
   - `GET /health`
   - transaction draft/post flow
   - allocation flow
   - reimbursement claim + receipt flow
   - dashboard and explainability endpoints

### 7) Post-Cutover Monitoring

For the first 24-48 hours:

- monitor API errors
- monitor insert/update latency
- verify new records appear correctly in reporting and revision timelines

## Rollback Plan

If validation fails or runtime issues appear:

1. Stop backend.
2. Revert `DATABASE_URL` to SQLite.
3. Restore SQLite backup if needed.
4. Restart backend and verify health + critical flows.

## Notes for This Codebase

- Monetary correctness depends on `*_minor` integer invariants.
- Do not introduce float conversions during migration.
- Keep migration idempotent where possible so dry-runs can be repeated safely.
