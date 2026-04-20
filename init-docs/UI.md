---

# 4. UI wireframes

I’ll keep these clean and product-level.

---

## 4.1 Main navigation

For a web-first product:

```text
┌──────────────────────────────────────────────────────────────┐
│ KharchaOS                                                   │
│--------------------------------------------------------------│
│ Dashboard | Transactions | Shared | Reimbursements | EMI     │
│ Accounts | Insights | Settings                                │
└──────────────────────────────────────────────────────────────┘
```

---

## 4.2 Dashboard wireframe

```text
┌──────────────────────────────────────────────────────────────┐
│ KharchaOS / Dashboard                                        │
├──────────────────────────────────────────────────────────────┤
│ This Month                                                   │
│ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐          │
│ │ Cash Outflow │ │ Net Expense  │ │ Recoverable  │          │
│ │ ₹48,200      │ │ ₹31,450      │ │ ₹8,600       │          │
│ └──────────────┘ └──────────────┘ └──────────────┘          │
│ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐          │
│ │ Reimbursable │ │ EMI Due      │ │ Pending In   │          │
│ │ ₹4,200       │ │ ₹6,800       │ │ ₹12,800      │          │
│ └──────────────┘ └──────────────┘ └──────────────┘          │
├──────────────────────────────────────────────────────────────┤
│ Spend Trend                                                  │
│ [ line chart: day wise cash outflow vs net expense ]         │
├──────────────────────────────────────────────────────────────┤
│ Top Categories                │ Recent Items                 │
│ Food ₹8,200                   │ Dinner @ Foo Bar ₹1000      │
│ Groceries ₹5,900              │ Grocery order ₹2800         │
│ Cabs ₹2,100                   │ Rent ₹15000                 │
│ EMI ₹6,800                    │ Cab ₹320                    │
├──────────────────────────────────────────────────────────────┤
│ Quick Actions                                                 │
│ [+ Add Transaction] [+ Shared Expense] [+ Reimbursement]     │
└──────────────────────────────────────────────────────────────┘
```

### UX notes

* top KPI cards should be clickable
* chart should allow toggle:

  * cash outflow
  * effective burden
  * net expense

---

## 4.3 Transactions list

```text
┌──────────────────────────────────────────────────────────────┐
│ Transactions                                                 │
├──────────────────────────────────────────────────────────────┤
│ Search [merchant / note / tag]                               │
│ Filters: [Date] [Account] [Category] [Type] [Shared] [More] │
├──────────────────────────────────────────────────────────────┤
│ Date       Merchant         Account      Paid   Net   Type   │
│ 01 Apr     Foo Bar          HDFC CC      1000   400   Shared │
│ 01 Apr     Blinkit          UPI SBI      2800   1200  Reimb  │
│ 31 Mar     Rent             Bank         15000 15000 Rent    │
│ 31 Mar     Uber             UPI HDFC     320    320   Cab    │
├──────────────────────────────────────────────────────────────┤
│ [Pagination / Infinite Scroll]                               │
└──────────────────────────────────────────────────────────────┘
```

### UX notes

* user should see both `Paid` and `Net`
* rows should have colored badges:

  * Shared
  * Reimbursable
  * EMI
  * Personal

---

## 4.4 Add transaction form

```text
┌──────────────────────────────────────────────────────────────┐
│ Add Transaction                                              │
├──────────────────────────────────────────────────────────────┤
│ Amount:        [ 1000 ]                                      │
│ Date:          [ 2026-04-01 ]                                │
│ Merchant:      [ Foo Bar ]                                   │
│ Account:       [ HDFC CC ▼ ]                                 │
│ Category:      [ Food ▼ ]                                    │
│ Type:          (•) Personal  ( ) Shared  ( ) Reimbursable    │
│ Notes:         [ dinner with team ]                          │
│                                                              │
│ [Cancel]                                   [Continue]        │
└──────────────────────────────────────────────────────────────┘
```

If user selects Shared, expand advanced section.

---

## 4.5 Shared expense creation screen

```text
┌──────────────────────────────────────────────────────────────┐
│ New Shared Expense                                           │
├──────────────────────────────────────────────────────────────┤
│ Title:          [ Dinner at Foo Bar ]                        │
│ Total Amount:   [ 1000 ]                                     │
│ Paid By:        [ You ▼ ]                                    │
│ Split Method:   [ Equal ▼ ]                                  │
│ Linked Txn:     [ Foo Bar / 01 Apr / HDFC CC / ₹1000 ]       │
├──────────────────────────────────────────────────────────────┤
│ Participants                                                 │
│ ------------------------------------------------------------ │
│ You            Share: [200]  Paid: [1000] Old Bal: [0]       │
│ Rahul          Share: [200]  Paid: [0]    Old Bal: [-200]    │
│ Aman           Share: [200]  Paid: [0]    Old Bal: [0]       │
│ Neha           Share: [200]  Paid: [0]    Old Bal: [0]       │
│ Sid            Share: [200]  Paid: [0]    Old Bal: [0]       │
│ [+ Add Person]                                               │
├──────────────────────────────────────────────────────────────┤
│ Computed Summary                                             │
│ Your Share:                  ₹200                            │
│ Collectible from Others:     ₹600                            │
│ Effective Burden:            ₹400                            │
│ Intrinsic Expense:           ₹200                            │
├──────────────────────────────────────────────────────────────┤
│ [Save Draft]                                 [Save Expense]  │
└──────────────────────────────────────────────────────────────┘
```

### UX notes

This screen is the heart of the app.
The computed summary should update live.

---

## 4.6 Shared expense detail screen

```text
┌──────────────────────────────────────────────────────────────┐
│ Dinner at Foo Bar                                            │
│ 01 Apr 2026 • Linked to transaction #TXN-129                │
├──────────────────────────────────────────────────────────────┤
│ Paid Amount                  ₹1000                           │
│ Your Share                   ₹200                            │
│ Collectible                  ₹600                            │
│ Effective Burden             ₹400                            │
│ Intrinsic Expense            ₹200                            │
├──────────────────────────────────────────────────────────────┤
│ Participant Breakdown                                          │
│ Rahul   Old Bal -200  Share 200  Collectible 0   New Bal 0   │
│ Aman    Old Bal 0     Share 200  Collectible 200 New Bal 200 │
│ Neha    Old Bal 0     Share 200  Collectible 200 New Bal 200 │
│ Sid     Old Bal 0     Share 200  Collectible 200 New Bal 200 │
├──────────────────────────────────────────────────────────────┤
│ [Mark Settled] [Edit] [Link Splitwise Record]                │
└──────────────────────────────────────────────────────────────┘
```

---

## 4.7 Reimbursement screen

```text
┌──────────────────────────────────────────────────────────────┐
│ Reimbursements                                               │
├──────────────────────────────────────────────────────────────┤
│ Transaction          Expected   Received   Pending   Status  │
│ Groceries Mar 30     1800       1000       800       Partial │
│ Team Lunch           1200       1200       0         Settled │
├──────────────────────────────────────────────────────────────┤
│ [Add Reimbursement]                                          │
└──────────────────────────────────────────────────────────────┘
```

---

## 4.8 EMI screen

```text
┌──────────────────────────────────────────────────────────────┐
│ EMI Tracker                                                  │
├──────────────────────────────────────────────────────────────┤
│ Merchant      Principal  Tenure  Monthly  Remaining  Due     │
│ iPhone        60000      12      5500     8          05 Apr  │
│ Laptop        45000      9       5200     3          12 Apr  │
├──────────────────────────────────────────────────────────────┤
│ This Month EMI Total: ₹10,700                                │
└──────────────────────────────────────────────────────────────┘
```

---

## 4.9 Splitwise reconciliation screen

Later, for Phase 1.5:

```text
┌──────────────────────────────────────────────────────────────┐
│ Splitwise Reconciliation                                     │
├──────────────────────────────────────────────────────────────┤
│ Imported Expense         Suggested Match         Status       │
│ Dinner Foo Bar ₹1000     TXN-129 Foo Bar ₹1000   Matched      │
│ Cab ₹430                 No match                Review       │
│ Grocery ₹2200            TXN-151 Blinkit ₹2200   Matched      │
├──────────────────────────────────────────────────────────────┤
│ [Approve Matches] [Review Unmatched]                         │
└──────────────────────────────────────────────────────────────┘
```

---

# 5. Key UI principles

## Principle 1

Always show **Paid** and **Net** separately.

## Principle 2

Do not hide the adjustment logic.
Users should see:

* old balance
* event share
* collectible
* effective burden

## Principle 3

On dashboards, default to **Net Expense**, but allow toggling to:

* Cash Outflow
* Intrinsic Expense
* Effective Burden

## Principle 4

Shared expense flows should feel calculator-like:
change numbers → results update instantly.

---