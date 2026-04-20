# KharchaOS Domain and Math Lockdown Design

**Date:** 2026-04-20  
**Status:** Approved for implementation planning

## 1) Scope

This document freezes V1 domain contracts, financial math rules, workflow states, and AI context contracts for KharchaOS.

V1 delivery scope is manual web entry first. AI ingestion is contract-defined only and is not enabled in V1 runtime.

## 2) Canonical Definitions

- **Paid Amount:** Raw outflow from selected account for the transaction.
- **Intrinsic Event Expense:** Your event-only share (`s_u`) before old debt effects.
- **Effective Burden:** Current event outflow minus collectible cash-in from participants.
- **Expected Net Expense:** Effective Burden minus expected reimbursements.
- **Realized Net Expense:** Effective Burden minus received reimbursements.
- **Pending Allocation:** Posted transaction whose component split is not finalized yet.

## 3) Global Conventions

- **Money storage:** integer minor units (paise) in all persisted financial fields (`*_minor`).
- **Currency:** INR only in V1.
- **Timezone:** `Asia/Kolkata` for reporting.
- **Event time capture:** full datetime required for transactions.
- **Balance sign:** `balance > 0` means they owe you, `balance < 0` means you owe them.

## 4) Domain Model (V1)

- **accounts**: payment instruments (credit card, bank, UPI, cash).
- **counterparties**: single shared registry used for both shared participants and reimbursers.
- **transactions**: canonical financial event envelope.
- **transaction_components**: composable allocations (`personal`, `shared`, `reimbursable`).
- **shared_expenses** and **shared_participants**: split details and participant balances.
- **reimbursement_claims**: transaction-scoped expected reimbursements.
- **receipt_allocations**: receipt-to-claim mappings.
- **unapplied_credits**: excess receipts scoped to reimburser.
- **revision_logs**: semantic change history with before/after payload snapshots.

## 5) Identity Contract

- Duplicate counterparty names are allowed in V1.
- Counterparties are uniquely identified by ID, not display name.
- Counterparty creation requires explicit user confirmation from search/create flow.
- `display_hint` is deferred to later phase.

## 6) Transaction State Machine

- `draft` -> `posted_pending_allocation` -> `posted_allocated` -> `voided`

Rules:
- Drafts are excluded from all metrics.
- Posting with missing required fields is blocked with inline errors.
- Posted transactions without finalized split remain `posted_pending_allocation`.
- `posted_pending_allocation` contributes full amount as personal until allocation completes.

## 7) Allocation and Restatement Rules

- V1 supports composable split in a single transaction (personal + shared + reimbursable).
- Initial entry does not require immediate strict component breakdown.
- Allocation completion triggers retroactive restatement by transaction `event_time`.
- Historical periods are auto-restated even if previously reviewed/closed.
- V1 reporting shows latest restated truth only (no as-of snapshots).

## 8) Shared Expense Math Contract

Notation per shared event:
- `T`: total
- `s_i`: participant share
- `c_i`: participant contribution
- `b_i`: pre-event balance from your perspective
- `b_i'`: post-event balance

Invariants:
- `sum(s_i) = T`
- `sum(c_i) = T`

Core formulas:
- `EventReceivable_i = s_i - c_i` (common case: you paid all, others `c_i = 0`)
- `b_i' = b_i + EventReceivable_i - EventPayableTo_i`
- Common case simplification: `b_i' = b_i + s_i`
- `EventCashIn_i = max(0, b_i') - max(0, b_i)`
- `IntrinsicEventExpense = s_u`
- `EffectiveBurden = c_u - sum(EventCashIn_i for i != u)`

Rounding:
- Compute in paise only.
- Deterministic remainder assignment by stable participant order.
- Sum of shares must reconcile exactly to `T`.

## 9) Reimbursement Contract

- Claims are transaction-scoped.
- Reimburser is mandatory for reimbursable components.
- Due date is optional in V1.
- Receipt allocation uses FIFO per reimburser.
- Over-receipt becomes `unapplied_credit` for that reimburser.
- `unapplied_credit` auto-applies to future claims for same reimburser.

Metrics:
- `ExpectedNetExpense = EffectiveBurden - R_expected`
- `RealizedNetExpense = EffectiveBurden - R_received`

## 10) Edit and Audit Contract

- Canonical posted records are user-editable.
- Every semantic edit writes a revision log entry with before/after snapshot.
- Correction reason is optional free text globally.
- Pre-event balance override requires mandatory override reason.
- Semantic edits trigger automatic downstream recomputation.
- Past settlements are preserved; edits generate delta adjustments instead of reopening historical settlement allocations.

## 11) Manual Entry Workflow Contract

- User can `Save as Draft` or `Post now`.
- `Post now` validates required fields and blocks on validation errors.
- `needs_adjustment` pattern is supported through `posted_pending_allocation` state.
- Allocation can be completed later without losing context.

## 12) AI Context Contract (Contract-Only in V1)

Hybrid policy for later activation:
- Auto-post only when confidence >= `0.90` and required fields are complete.
- Else route to draft confirmation.

Persisted provenance fields:
- `raw_text`
- `parsed_payload`
- `parser_version`
- `confidence_score`
- `source_channel`
- `idempotency_key`

Backend remains final authority for schema validation and all financial computations.

## 13) Out of Scope for V1

- Multi-currency support
- As-of historical reporting snapshots
- AI runtime ingestion execution
- Splitwise bi-directional sync
- Advanced counterparty dedup/merge UX
