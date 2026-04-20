# KharchaOS V1 Sprint Execution Checklist Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build KharchaOS V1 manual web MVP with trustworthy domain math, lifecycle-safe workflows, and auditable financial recomputation.

**Architecture:** FastAPI + PostgreSQL backend with explicit state machines and revision logs; React frontend for manual capture and explainable financial views; deterministic paise-based compute engine for shared and reimbursement logic.

**Tech Stack:** Python, FastAPI, SQLAlchemy, Alembic, PostgreSQL, pytest, React, TypeScript, Tailwind CSS, Vite.

---

## Plan Inputs

- Domain source of truth: `docs/superpowers/specs/2026-04-20-kharchaos-domain-math-design.md`
- Existing product docs: `init-docs/`

## Sprint Cadence

- 8 sprints, each designed for 1 week.
- Every sprint ends with backend tests, frontend checks, and a tagged commit.

---

### Task 1: Sprint 0 - Foundation and Contracts in Code

**Files:**
- Create: `backend/pyproject.toml`
- Create: `backend/app/main.py`
- Create: `backend/app/core/config.py`
- Create: `backend/app/db/session.py`
- Create: `backend/app/models/__init__.py`
- Create: `backend/alembic.ini`
- Create: `backend/alembic/env.py`
- Create: `backend/tests/test_health.py`
- Create: `frontend/package.json`
- Create: `frontend/src/main.tsx`
- Create: `frontend/src/App.tsx`
- Create: `frontend/src/index.css`

- [ ] Initialize backend project and dependencies in `backend/pyproject.toml`.
- [ ] Add minimal FastAPI app with `/health` endpoint in `backend/app/main.py`.
- [ ] Add DB session factory in `backend/app/db/session.py`.
- [ ] Add Alembic config files and connect metadata imports.
- [ ] Add backend smoke test for `/health` in `backend/tests/test_health.py`.
- [ ] Run: `cd backend && pytest -q`
- [ ] Expected: health smoke test passes.
- [ ] Initialize frontend Vite React TypeScript project files.
- [ ] Add base app shell with nav placeholders in `frontend/src/App.tsx`.
- [ ] Run: `cd frontend && npm install && npm run build`
- [ ] Expected: frontend build succeeds.
- [ ] Commit: `chore: scaffold backend frontend foundation`

---

### Task 2: Sprint 1 - Transaction Lifecycle (Draft, Post, Void)

**Files:**
- Create: `backend/app/models/transaction.py`
- Create: `backend/app/schemas/transaction.py`
- Create: `backend/app/api/transactions.py`
- Create: `backend/app/services/transaction_service.py`
- Create: `backend/tests/test_transactions_lifecycle.py`
- Modify: `backend/app/main.py`
- Create: `frontend/src/features/transactions/TransactionForm.tsx`
- Create: `frontend/src/features/transactions/TransactionList.tsx`
- Modify: `frontend/src/App.tsx`

- [ ] Write failing lifecycle tests for `draft`, `posted_pending_allocation`, and `voided` transitions.
- [ ] Run: `cd backend && pytest backend/tests/test_transactions_lifecycle.py -q`
- [ ] Expected: tests fail for missing models/routes.
- [ ] Implement transaction model with required fields and lifecycle enum.
- [ ] Implement create/update/post/void service rules.
- [ ] Add API routes: create draft, post now, void transaction, list transactions.
- [ ] Re-run lifecycle tests and fix failures.
- [ ] Add frontend transaction form with `Save as Draft` and `Post now` controls.
- [ ] Add inline validation messaging for failed `Post now` attempts.
- [ ] Add transaction list showing state and key fields.
- [ ] Run: `cd frontend && npm run build`
- [ ] Run: `cd backend && pytest -q`
- [ ] Expected: lifecycle tests and smoke tests pass.
- [ ] Commit: `feat: add transaction lifecycle with draft post and void`

---

### Task 3: Sprint 2 - Composable Allocation Engine

**Files:**
- Create: `backend/app/models/transaction_component.py`
- Create: `backend/app/schemas/allocation.py`
- Create: `backend/app/api/allocations.py`
- Create: `backend/app/services/allocation_service.py`
- Create: `backend/tests/test_allocation_states.py`
- Create: `frontend/src/features/allocations/AllocationEditor.tsx`
- Modify: `frontend/src/features/transactions/TransactionForm.tsx`

- [ ] Write failing tests for allocation completion and state transition to `posted_allocated`.
- [ ] Add tests for pending allocation rule (full amount treated as personal).
- [ ] Run: `cd backend && pytest backend/tests/test_allocation_states.py -q`
- [ ] Expected: failing tests for missing allocation engine.
- [ ] Implement `transaction_components` model (`personal`, `shared`, `reimbursable`).
- [ ] Implement allocation API to save components for posted transactions.
- [ ] Enforce sum equality only at allocation finalization, not at initial entry.
- [ ] Implement recomputation trigger for allocation completion.
- [ ] Build frontend allocation editor for pending transactions.
- [ ] Show pending banner in transaction details until allocation is finalized.
- [ ] Run: `cd backend && pytest -q`
- [ ] Run: `cd frontend && npm run build`
- [ ] Expected: allocation tests and full backend suite pass.
- [ ] Commit: `feat: add composable allocation workflow`

---

### Task 4: Sprint 3 - Shared Expense Math Engine

**Files:**
- Create: `backend/app/models/shared_expense.py`
- Create: `backend/app/models/shared_participant.py`
- Create: `backend/app/services/shared_math_service.py`
- Create: `backend/app/api/shared_expenses.py`
- Create: `backend/tests/test_shared_math_engine.py`
- Create: `frontend/src/features/shared/SharedExpenseForm.tsx`
- Create: `frontend/src/features/shared/SharedExpenseDetail.tsx`

- [ ] Write failing tests for core formulas: `EventCashIn_i`, `IntrinsicEventExpense`, `EffectiveBurden`.
- [ ] Add scenario tests for no prior debt, full debt offset, and partial offset.
- [ ] Run: `cd backend && pytest backend/tests/test_shared_math_engine.py -q`
- [ ] Expected: formula tests fail before implementation.
- [ ] Implement shared expense and participant models with paise fields.
- [ ] Implement deterministic remainder distribution by stable participant order.
- [ ] Implement pre-event balance auto-derive from ledger.
- [ ] Implement optional pre-event override with mandatory override reason.
- [ ] Expose shared expense create/read APIs with computed summary fields.
- [ ] Build frontend shared form with live computed summary.
- [ ] Build shared detail view with per-participant breakdown.
- [ ] Run: `cd backend && pytest -q`
- [ ] Run: `cd frontend && npm run build`
- [ ] Expected: all shared scenario tests pass exactly in paise.
- [ ] Commit: `feat: add shared expense formulas and workflows`

---

### Task 5: Sprint 4 - Reimbursement Claims and Receipt Allocation

**Files:**
- Create: `backend/app/models/reimbursement_claim.py`
- Create: `backend/app/models/receipt_allocation.py`
- Create: `backend/app/models/unapplied_credit.py`
- Create: `backend/app/services/reimbursement_service.py`
- Create: `backend/app/api/reimbursements.py`
- Create: `backend/tests/test_reimbursement_fifo.py`
- Create: `frontend/src/features/reimbursements/ReimbursementTable.tsx`

- [ ] Write failing tests for transaction-scoped claims with mandatory reimburser.
- [ ] Add failing tests for FIFO allocation per reimburser.
- [ ] Add failing tests for over-receipt flow to `unapplied_credit` and auto-apply.
- [ ] Run: `cd backend && pytest backend/tests/test_reimbursement_fifo.py -q`
- [ ] Expected: reimbursement tests fail before implementation.
- [ ] Implement claims model and status progression (`pending`, `partial`, `settled`).
- [ ] Implement receipt allocation engine with reimburser-scoped FIFO.
- [ ] Implement unapplied credit ledger and future auto-application.
- [ ] Add APIs to create claims, record receipts, and list claim status.
- [ ] Build reimbursement list UI with expected/received/pending columns.
- [ ] Run: `cd backend && pytest -q`
- [ ] Run: `cd frontend && npm run build`
- [ ] Expected: reimbursement suite passes including overflow scenarios.
- [ ] Commit: `feat: add reimbursement claims fifo and unapplied credits`

---

### Task 6: Sprint 5 - Revisions and Retroactive Recomputation

**Files:**
- Create: `backend/app/models/revision_log.py`
- Create: `backend/app/services/recompute_service.py`
- Create: `backend/app/services/revision_service.py`
- Create: `backend/tests/test_retroactive_recompute.py`
- Create: `frontend/src/features/audit/RevisionTimeline.tsx`
- Modify: `backend/app/services/transaction_service.py`
- Modify: `backend/app/services/allocation_service.py`

- [ ] Write failing tests for semantic edit revision capture (`before` and `after`).
- [ ] Add failing tests for retroactive restatement by `event_time`.
- [ ] Add failing tests proving closed periods are auto-restated.
- [ ] Add failing tests proving settled reimbursements remain preserved and delta adjustments are generated.
- [ ] Run: `cd backend && pytest backend/tests/test_retroactive_recompute.py -q`
- [ ] Expected: recomputation tests fail before services exist.
- [ ] Implement revision log model and revision write hooks on semantic edits.
- [ ] Implement recompute service graph for impacted derived data.
- [ ] Wire recompute triggers into transaction and allocation updates.
- [ ] Build revision timeline UI with actor, time, reason, and before/after summary.
- [ ] Run: `cd backend && pytest -q`
- [ ] Run: `cd frontend && npm run build`
- [ ] Expected: recompute and revision tests pass.
- [ ] Commit: `feat: add revision audit and retroactive recompute`

---

### Task 7: Sprint 6 - Reporting and Explainability Views

**Files:**
- Create: `backend/app/services/reporting_service.py`
- Create: `backend/app/api/reports.py`
- Create: `backend/tests/test_reporting_truth.py`
- Create: `frontend/src/features/dashboard/Dashboard.tsx`
- Create: `frontend/src/features/explain/WhyThisNumber.tsx`

- [ ] Write failing tests for dashboard metrics using latest restated truth.
- [ ] Add tests for draft exclusion from all reporting aggregates.
- [ ] Add tests for expected vs realized net calculations.
- [ ] Run: `cd backend && pytest backend/tests/test_reporting_truth.py -q`
- [ ] Expected: reporting tests fail before implementation.
- [ ] Implement reporting service for paid, intrinsic, effective, expected net, realized net.
- [ ] Implement `Asia/Kolkata` aggregation boundaries for day and month views.
- [ ] Implement explainability endpoint returning formula components for each number.
- [ ] Build dashboard cards and trend placeholders tied to report API.
- [ ] Build "Why this number?" panel on transaction/shared details.
- [ ] Run: `cd backend && pytest -q`
- [ ] Run: `cd frontend && npm run build`
- [ ] Expected: reporting suite passes with deterministic totals.
- [ ] Commit: `feat: add reporting metrics and explainability views`

---

### Task 8: Sprint 7 - Hardening, QA, and V1 Release Candidate

**Files:**
- Create: `backend/tests/test_contract_invariants.py`
- Create: `backend/tests/test_end_to_end_v1_flow.py`
- Create: `frontend/src/features/qa/Fixtures.ts`
- Create: `docs/release/v1-checklist.md`
- Modify: `README.md`

- [ ] Write contract invariant tests for money precision, state transitions, and sign conventions.
- [ ] Write end-to-end backend flow test: draft -> posted_pending_allocation -> posted_allocated -> reimbursement receipt -> revision edit -> restatement.
- [ ] Run: `cd backend && pytest backend/tests/test_contract_invariants.py backend/tests/test_end_to_end_v1_flow.py -q`
- [ ] Expected: all invariant and e2e tests pass.
- [ ] Create QA fixture set for realistic data scenarios (shared, debt offset, reimbursements, overflow credit).
- [ ] Execute manual QA checklist against the frontend flows.
- [ ] Add release checklist doc with migration, rollback, and smoke checks.
- [ ] Run: `cd backend && pytest -q`
- [ ] Run: `cd frontend && npm run build`
- [ ] Expected: full test suite and build pass.
- [ ] Tag release candidate: `v1.0.0-rc1`
- [ ] Commit: `chore: finalize v1 release candidate checklist`

---

## Cross-Sprint Non-Negotiable Rules

- [ ] Never use float fields for monetary persistence.
- [ ] Keep all math in paise integers from persistence through computation.
- [ ] Every semantic edit must create a revision log entry.
- [ ] Draft records must never affect reporting numbers.
- [ ] Reimburser-scoped FIFO is the only valid receipt allocation strategy.
- [ ] Over-receipt must always route to `unapplied_credit`.
- [ ] Pre-event balance override must include mandatory override reason.
- [ ] All reporting uses latest restated truth in `Asia/Kolkata`.

## V1 Deferred (Documented, Not Implemented)

- [ ] AI ingestion execution runtime (contract remains documented only).
- [ ] Multi-currency.
- [ ] As-of date snapshot reporting.
- [ ] Advanced counterparty dedup and merge UX.
