import { useState } from 'react'

const API_BASE = 'http://localhost:8000'

type ExplainPayload = {
  transaction_id: number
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

export function WhyThisNumber() {
  const [transactionId, setTransactionId] = useState('')
  const [data, setData] = useState<ExplainPayload | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)

  async function explain() {
    if (!transactionId) {
      return
    }

    setError(null)
    setLoading(true)
    try {
      const response = await fetch(`${API_BASE}/reports/transactions/${transactionId}/explain`)
      if (!response.ok) {
        const body = await response.json()
        throw new Error(body.detail ?? 'Unable to fetch explanation.')
      }
      const payload = (await response.json()) as ExplainPayload
      setData(payload)
    } catch (explainError) {
      setData(null)
      setError(explainError instanceof Error ? explainError.message : 'Unable to fetch explanation.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <section className="card card-wide">
      <h2>Why This Number?</h2>
      <div className="field-grid">
        <label>
          Transaction ID
          <input
            value={transactionId}
            onChange={(event) => setTransactionId(event.target.value)}
            type="number"
            min="1"
            placeholder="e.g. 5"
          />
        </label>
      </div>

      <div className="action-row">
        <button type="button" onClick={explain} disabled={loading || !transactionId}>
          Explain
        </button>
      </div>

      {error ? <p className="error-text">{error}</p> : null}

      {data ? (
        <div className="summary-grid">
          <p>Paid: {toRupees(data.paid_amount_minor)} INR</p>
          <p>Intrinsic: {toRupees(data.intrinsic_expense_minor)} INR</p>
          <p>Effective: {toRupees(data.effective_burden_minor)} INR</p>
          <p>Expected Reimb.: {toRupees(data.expected_reimbursement_minor)} INR</p>
          <p>Received Reimb.: {toRupees(data.received_reimbursement_minor)} INR</p>
          <p>Expected Net: {toRupees(data.expected_net_expense_minor)} INR</p>
          <p>Realized Net: {toRupees(data.realized_net_expense_minor)} INR</p>
        </div>
      ) : (
        <p>Enter a transaction ID to inspect the calculation chain.</p>
      )}
    </section>
  )
}
