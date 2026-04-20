# KharchaOS — Product Requirements Document (PRD)

## 1. Overview

**Product Name:** KharchaOS  
**Type:** Personal Expense Operating System  
**Version:** MVP (v1)

KharchaOS is a personal finance system designed to track **actual net spend**, not just raw outgoing payments. It consolidates expenses across multiple payment methods and adjusts for shared expenses, reimbursements, and prior debts to compute true personal expenditure.

---

## 2. Problem Statement

Users today face fragmented financial tracking due to:

- Multiple payment sources (credit cards, UPI, bank accounts)
- Shared expenses (Splitwise-like scenarios)
- Reimbursements (groceries, office spends)
- EMI obligations
- Lack of clarity between "paid amount" vs "actual expense"

Existing tools:
- Track payments (not actual spend)
- Do not handle prior debt adjustments properly
- Do not combine reimbursements + shared expense logic

---

## 3. Product Vision

> “Track what you paid, what you actually spent, and what should come back.”

KharchaOS aims to provide:
- Unified expense tracking
- Accurate personal spend calculation
- Clean financial visibility
- Intelligent insights (future phase)

---

## 4. Core Concepts

Each transaction has multiple layers:

### 4.1 Paid Amount
Amount deducted from your account

### 4.2 Personal Share
Your share in the expense

### 4.3 Recoverable Amount
Money others owe you

### 4.4 Reimbursable Amount
Money expected to be reimbursed

### 4.5 Net Expense
Net Expense = Personal Share + Non-Recoverable Amount - Reimbursements


---

## 5. Phase-wise Roadmap

### Phase 0 — Design
- PRD
- Data model
- Expense logic
- UX flows

---

### Phase 1 — Manual MVP

#### Features:
- Account creation (CC, UPI, bank)
- Manual transaction entry
- Categorization
- Shared expense tracking
- Reimbursement tracking
- EMI tracking
- Dashboard

---

### Phase 1.5 — Splitwise Integration (Import Only)

#### Features:
- Connect Splitwise
- Fetch:
  - Groups
  - Friends
  - Expenses
- Store raw data
- Compute derived expense
- Reconciliation UI

---

### Phase 2 — Automation

- Rule-based categorization
- CSV import
- Recurring expense detection
- Bulk edits

---

### Phase 3 — Insights

- Spend trends
- Category analysis
- Budget alerts
- Reimbursement reminders
- Spending predictions

---

## 6. Functional Modules

---

### 6.1 Account Module

Tracks all payment sources.

#### Fields:
- id
- name
- type (credit_card / bank / upi / cash)
- provider
- last4
- billing_cycle_start
- billing_cycle_end

---

### 6.2 Transaction Module

Central ledger.

#### Fields:
- id
- account_id
- amount
- date_time
- merchant
- raw_description
- category_id
- type
- tags
- notes

---

### 6.3 Category Module

#### Categories:
- Rent
- Food
- Groceries
- Cab
- Travel
- EMI
- Bills
- Shopping
- Shared
- Reimbursable
- Misc

---

### 6.4 Shared Expense Module

#### Fields:
- id
- total_amount
- paid_by
- split_type (equal / exact / percentage)

#### Participant:
- name
- share
- owed_before
- adjustment
- effective_share

---

### 6.5 Reimbursement Module

#### Fields:
- transaction_id
- reimburser
- amount_expected
- amount_received
- status (pending / partial / settled)

---

### 6.6 EMI Module

#### Fields:
- transaction_id
- principal
- tenure_months
- monthly_amount
- remaining_months

---

### 6.7 Reporting Module

#### Views:
- Daily spend
- Monthly spend
- Category-wise spend
- Shared expense view
- Reimbursement view
- EMI dashboard

---

## 7. Splitwise Integration Design

### Mode: Import Only

---

### Tables

#### Raw Tables:
- splitwise_connection
- splitwise_groups
- splitwise_friends
- splitwise_expenses_raw
- splitwise_sync_runs

#### Derived Tables:
- shared_expense_records
- person_balance_ledger
- reconciliation_links

---

### Sync Flow

1. Authenticate Splitwise
2. Fetch data incrementally
3. Store raw response
4. Normalize data
5. Generate derived records
6. Match with local transactions
7. Show unmatched items

---

### Design Principle

> Splitwise is an input source, not the source of truth.

---

## 8. Tech Stack

### Backend
- Python (FastAPI)
- SQLAlchemy
- PostgreSQL
- Redis
- Celery / RQ

### Frontend
- React (TypeScript)
- Tailwind CSS

### Deployment
- Docker
- Render / Fly / AWS

---

## 9. Folder Structure

### Backend
backend/
app/
api/
models/
schemas/
services/
transactions/
splitwise/
reimbursements/
emi/
reports/
workers/

### Frontend
frontend/
src/
components/
pages/
features/
dashboard/
transactions/
shared/
reimbursements/
emi/

## 10. Database Schema (Core Tables)

- users
- accounts
- transactions
- categories
- shared_expenses
- shared_expense_participants
- reimbursements
- emi_plans
- splitwise_expenses_raw
- reconciliation_links

---

## 11. API Endpoints (MVP)

### Accounts
- POST /accounts



## UI Principles

- Show both Paid Amount and Net Expense everywhere
- Shared expense screen must compute live participant-level adjustments
- Dashboard should default to Net Expense
- Provide toggles for Cash Outflow / Effective Burden / Net Expense
- Reimbursement and Shared modules should be linked to original transactions

For each shared expense event:

- `T`: total amount
- `s_i`: participant share
- `c_i`: participant contribution
- `b_i`: pre-event balance from my perspective
  - positive => they owe me
  - negative => I owe them

Derived:
- `b_i' = b_i + s_i` (when I paid and they did not)
- `EventCashIn_i = max(0, b_i + s_i) - max(0, b_i)`
- `IntrinsicEventExpense = s_u`
- `EffectiveBurden = c_u - Σ(EventCashIn_i)`
- `ExpectedNetExpense = EffectiveBurden - ExpectedReimbursement`
- `RealizedNetExpense = EffectiveBurden - ReceivedReimbursement`