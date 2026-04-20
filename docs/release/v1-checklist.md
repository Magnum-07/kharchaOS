# KharchaOS V1 Release Checklist

## Scope Lock

- [x] Domain and math contract frozen in `docs/superpowers/specs/2026-04-20-kharchaos-domain-math-design.md`
- [x] Sprint execution checklist reviewed in `docs/superpowers/plans/2026-04-20-kharchaos-v1-sprint-execution-checklist.md`
- [x] Deferred scope unchanged (AI runtime execution, multi-currency, as-of reporting)

## Backend Verification

- [x] Run `PATH="$HOME/Library/Python/3.9/bin:$PATH" pytest -q` in `backend/`
- [x] Confirm all tests pass, including:
  - `test_transactions_lifecycle.py`
  - `test_allocation_states.py`
  - `test_shared_math_engine.py`
  - `test_reimbursement_fifo.py`
  - `test_retroactive_recompute.py`
  - `test_reporting_truth.py`
  - `test_contract_invariants.py`
  - `test_end_to_end_v1_flow.py`
- [x] Manual smoke checks for endpoints:
  - `GET /health`
  - `POST /transactions/draft`
  - `POST /transactions/{id}/post`
  - `POST /transactions/{id}/allocation`
  - `POST /shared-expenses`
  - `POST /reimbursements/claims`
  - `POST /reimbursements/receipts`
  - `GET /reports/dashboard?month=YYYY-MM`
  - `GET /revisions?entity_type=transaction&entity_id={id}`

## Frontend Verification

- [x] Run `npm run build` in `frontend/`
- [ ] Manual flow checks:
  - Draft and post transaction
  - Allocation editor for pending transactions
  - Shared expense creation and participant breakdown
  - Reimbursement claim creation and receipt recording
  - Revision timeline lookup
  - Dashboard month switch and metric visibility
  - "Why this number?" transaction explainability

## Data and Safety Checks

- [x] Monetary columns use `*_minor` integer values only
- [x] Draft records excluded from dashboard/report metrics
- [x] FIFO allocation remains reimburser-scoped only
- [x] Over-receipt lands in unapplied credit and auto-applies on new claim creation
- [x] Semantic edits write revision logs with before/after snapshots
- [x] Closed period restatement remains automatic

## Release Readiness

- [x] `frontend/src/features/qa/Fixtures.ts` reviewed and usable for demo/QA seed data
- [x] Root `README.md` onboarding and runbook verified
- [x] Any environment assumptions documented (Python executable, PATH caveats)
- [x] Known gaps or tech debt listed before handoff

### Known Gaps / Tech Debt (Current)

- Frontend manual flow checklist is not browser-automated yet and still requires a human walkthrough.
- Runtime database remains SQLite by default; PostgreSQL migration is planned in `docs/future-data-migration-sqlite-to-db.md`.
- AI runtime ingestion remains intentionally deferred in V1.

## Rollback and Recovery

- [x] SQLite backup taken (`kharchaos.db`) before release validation
- [x] Clear rollback instructions documented for local validation state reset:
  - stop app
  - remove `kharchaos.db`
  - restart app (auto-creates schema)
- [x] Re-run full backend and frontend verification after rollback rehearsal
