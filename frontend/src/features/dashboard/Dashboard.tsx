import { useEffect, useState } from 'react'

const API_BASE = 'http://localhost:8000'

type DashboardMetrics = {
  month: string
  paid_amount_minor: number
  intrinsic_expense_minor: number
  effective_burden_minor: number
  expected_reimbursement_minor: number
  received_reimbursement_minor: number
  expected_net_expense_minor: number
  realized_net_expense_minor: number
}

function toRupees(minor: number): string {
  return (minor / 100).toFixed(2)
}

function currentMonth(): string {
  const now = new Date()
  const month = String(now.getMonth() + 1).padStart(2, '0')
  return `${now.getFullYear()}-${month}`
}

export function Dashboard() {
  const [month, setMonth] = useState(currentMonth())
  const [metrics, setMetrics] = useState<DashboardMetrics | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let active = true

    async function load() {
      try {
        setError(null)
        const response = await fetch(`${API_BASE}/reports/dashboard?month=${encodeURIComponent(month)}`)
        if (!response.ok) {
          throw new Error('Unable to load dashboard metrics.')
        }

        const data = (await response.json()) as DashboardMetrics
        if (active) {
          setMetrics(data)
        }
      } catch (loadError) {
        if (active) {
          setError(loadError instanceof Error ? loadError.message : 'Unable to load dashboard metrics.')
        }
      }
    }

    void load()
    return () => {
      active = false
    }
  }, [month])

  return (
    <section className="card card-wide">
      <h2>Dashboard</h2>
      <div className="field-grid">
        <label>
          Month (YYYY-MM)
          <input value={month} onChange={(event) => setMonth(event.target.value)} placeholder="2026-04" />
        </label>
      </div>

      {error ? <p className="error-text">{error}</p> : null}

      {metrics ? (
        <div className="summary-grid">
          <p>Paid: {toRupees(metrics.paid_amount_minor)} INR</p>
          <p>Intrinsic: {toRupees(metrics.intrinsic_expense_minor)} INR</p>
          <p>Effective: {toRupees(metrics.effective_burden_minor)} INR</p>
          <p>Expected Reimb.: {toRupees(metrics.expected_reimbursement_minor)} INR</p>
          <p>Received Reimb.: {toRupees(metrics.received_reimbursement_minor)} INR</p>
          <p>Expected Net: {toRupees(metrics.expected_net_expense_minor)} INR</p>
          <p>Realized Net: {toRupees(metrics.realized_net_expense_minor)} INR</p>
        </div>
      ) : (
        <p>No metrics yet.</p>
      )}
    </section>
  )
}
