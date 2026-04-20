import { useState } from 'react'

import { AllocationEditor } from './features/allocations/AllocationEditor'
import { RevisionTimeline } from './features/audit/RevisionTimeline'
import { Dashboard } from './features/dashboard/Dashboard'
import { WhyThisNumber } from './features/explain/WhyThisNumber'
import { ReimbursementTable } from './features/reimbursements/ReimbursementTable'
import { SharedExpenseDetail } from './features/shared/SharedExpenseDetail'
import { SharedExpenseForm, type SharedExpenseResult } from './features/shared/SharedExpenseForm'
import { TransactionForm } from './features/transactions/TransactionForm'
import { TransactionList, type Transaction } from './features/transactions/TransactionList'

function App() {
  const [refreshSignal, setRefreshSignal] = useState(0)
  const [allocationTarget, setAllocationTarget] = useState<Transaction | null>(null)
  const [latestSharedExpense, setLatestSharedExpense] = useState<SharedExpenseResult | null>(null)

  function refreshData() {
    setRefreshSignal((value) => value + 1)
  }

  return (
    <div className="app-shell">
      <header className="top-nav">
        <p className="brand">KharchaOS</p>
        <nav>
          <a href="#">Dashboard</a>
          <a href="#">Transactions</a>
          <a href="#">Shared</a>
          <a href="#">Reimbursements</a>
          <a href="#">EMI</a>
          <a href="#">Accounts</a>
        </nav>
      </header>

      <main className="content-grid">
        <Dashboard />

        <TransactionForm onSaved={refreshData} />

        {allocationTarget ? (
          <AllocationEditor
            transactionId={allocationTarget.id}
            totalAmountMinor={allocationTarget.amount_minor ?? 0}
            onSaved={() => {
              setAllocationTarget(null)
              refreshData()
            }}
            onCancel={() => setAllocationTarget(null)}
          />
        ) : null}

        <TransactionList
          refreshSignal={refreshSignal}
          onStartAllocation={(transaction) => setAllocationTarget(transaction)}
        />

        <ReimbursementTable refreshSignal={refreshSignal} />
        <RevisionTimeline />
        <WhyThisNumber />

        <SharedExpenseForm onCreated={(result) => setLatestSharedExpense(result)} />
        <SharedExpenseDetail expense={latestSharedExpense} />

        <section className="card">
          <h2>State Model</h2>
          <p>{"draft -> posted_pending_allocation -> posted_allocated -> voided"}</p>
        </section>

        <section className="card">
          <h2>Financial Mode</h2>
          <p>INR only, paise integer storage, Asia/Kolkata reporting timezone.</p>
        </section>
      </main>
    </div>
  )
}

export default App
