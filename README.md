# KharchaOS (V1 Manual MVP)

KharchaOS is a personal finance system focused on **actual net spend**, not just raw cash outflow.

Current implementation includes:

- transaction lifecycle (`draft -> posted_pending_allocation -> posted_allocated -> voided`)
- composable allocation components (`personal`, `shared`, `reimbursable`)
- shared-expense math with prior-balance handling
- transaction-scoped reimbursements with FIFO allocation per reimburser
- unapplied credit carry-forward and auto-apply
- revision logs and retroactive restatement behavior
- dashboard metrics and transaction explainability endpoints

## Project Structure

- `backend/` FastAPI + SQLAlchemy API
- `frontend/` React + TypeScript app
- `docs/superpowers/specs/` frozen domain/math contracts
- `docs/superpowers/plans/` sprint-by-sprint implementation plan
- `docs/release/` release checklist and handoff docs

## Ports

- Backend API (FastAPI): `http://localhost:8000`
- Frontend dev server (Vite default): `http://localhost:5173`
- Frontend API calls currently target backend at `http://localhost:8000`

## Backend Runbook

This environment uses system Python for installed test tooling.

```bash
cd backend
PATH="$HOME/Library/Python/3.9/bin:$PATH" pytest -q
```

Run API locally (example):

```bash
cd backend
python3 -m uvicorn app.main:app --reload
```

## Frontend Runbook

```bash
cd frontend
npm install
npm run build
npm run dev
```

Frontend dev server runs on `http://localhost:5173` by default and expects backend at `http://localhost:8000`.

## Key API Surfaces

- `POST /transactions/draft`
- `POST /transactions/{id}/post`
- `POST /transactions/{id}/allocation`
- `POST /shared-expenses`
- `POST /reimbursements/claims`
- `POST /reimbursements/receipts`
- `GET /reports/dashboard?month=YYYY-MM`
- `GET /reports/transactions/{transaction_id}/explain`
- `GET /revisions?entity_type=transaction&entity_id={id}`

## QA Fixtures

Use `frontend/src/features/qa/Fixtures.ts` for deterministic sample scenarios across:

- transaction lifecycle
- shared debt offset behavior
- reimbursement expected vs received gaps
- over-receipt credit behavior

## Verification

For release verification steps, see:

- `docs/release/v1-checklist.md`
