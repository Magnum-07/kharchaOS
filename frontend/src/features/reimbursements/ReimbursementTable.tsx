import { useEffect, useState } from 'react'

const API_BASE = 'http://localhost:8000'

type Claim = {
  id: number
  transaction_id: number
  reimburser_id: string
  amount_expected_minor: number
  amount_received_minor: number
  amount_pending_minor: number
  status: 'pending' | 'partial' | 'settled'
}

type Props = {
  refreshSignal: number
}

function toMinorUnits(value: string): number {
  if (!value) {
    return 0
  }
  return Math.round(Number(value) * 100)
}

function toRupees(amountMinor: number): string {
  return (amountMinor / 100).toFixed(2)
}

export function ReimbursementTable({ refreshSignal }: Props) {
  const [claims, setClaims] = useState<Claim[]>([])
  const [error, setError] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)

  const [transactionId, setTransactionId] = useState('')
  const [reimburserForClaim, setReimburserForClaim] = useState('')
  const [expectedAmount, setExpectedAmount] = useState('')

  const [reimburserForReceipt, setReimburserForReceipt] = useState('')
  const [receivedAmount, setReceivedAmount] = useState('')
  const [lastCreditInfo, setLastCreditInfo] = useState<string | null>(null)

  async function loadClaims() {
    try {
      const response = await fetch(`${API_BASE}/reimbursements/claims`)
      if (!response.ok) {
        throw new Error('Unable to load reimbursement claims.')
      }
      const data = (await response.json()) as Claim[]
      setClaims(data)
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : 'Unable to load reimbursement claims.')
    }
  }

  useEffect(() => {
    void loadClaims()
  }, [refreshSignal])

  async function createClaim() {
    setError(null)
    setLoading(true)

    try {
      const response = await fetch(`${API_BASE}/reimbursements/claims`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          transaction_id: Number(transactionId),
          reimburser_id: reimburserForClaim,
          amount_expected_minor: toMinorUnits(expectedAmount),
        }),
      })

      if (!response.ok) {
        const body = await response.json()
        throw new Error(body.detail ?? 'Unable to create reimbursement claim.')
      }

      setTransactionId('')
      setReimburserForClaim('')
      setExpectedAmount('')
      await loadClaims()
    } catch (submitError) {
      setError(submitError instanceof Error ? submitError.message : 'Unable to create reimbursement claim.')
    } finally {
      setLoading(false)
    }
  }

  async function recordReceipt() {
    setError(null)
    setLoading(true)

    try {
      const response = await fetch(`${API_BASE}/reimbursements/receipts`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          reimburser_id: reimburserForReceipt,
          amount_received_minor: toMinorUnits(receivedAmount),
        }),
      })

      if (!response.ok) {
        const body = await response.json()
        throw new Error(body.detail ?? 'Unable to record receipt.')
      }

      const receiptResult = await response.json()
      setLastCreditInfo(
        `Unapplied credit for ${receiptResult.reimburser_id}: ${toRupees(receiptResult.unapplied_credit_minor)} INR`
      )

      setReimburserForReceipt('')
      setReceivedAmount('')
      await loadClaims()
    } catch (receiptError) {
      setError(receiptError instanceof Error ? receiptError.message : 'Unable to record receipt.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <section className="card card-wide">
      <h2>Reimbursements</h2>

      <div className="field-grid reimbursement-grid">
        <label>
          Transaction ID
          <input
            value={transactionId}
            onChange={(event) => setTransactionId(event.target.value)}
            type="number"
            min="1"
            placeholder="e.g. 4"
          />
        </label>
        <label>
          Reimburser
          <input
            value={reimburserForClaim}
            onChange={(event) => setReimburserForClaim(event.target.value)}
            placeholder="rahul"
          />
        </label>
        <label>
          Expected Amount (INR)
          <input
            value={expectedAmount}
            onChange={(event) => setExpectedAmount(event.target.value)}
            type="number"
            min="0"
            step="0.01"
          />
        </label>
      </div>

      <div className="action-row">
        <button type="button" onClick={createClaim} disabled={loading}>
          Add Claim
        </button>
      </div>

      <div className="field-grid reimbursement-grid">
        <label>
          Receipt Reimburser
          <input
            value={reimburserForReceipt}
            onChange={(event) => setReimburserForReceipt(event.target.value)}
            placeholder="rahul"
          />
        </label>
        <label>
          Received Amount (INR)
          <input
            value={receivedAmount}
            onChange={(event) => setReceivedAmount(event.target.value)}
            type="number"
            min="0"
            step="0.01"
          />
        </label>
      </div>

      <div className="action-row">
        <button type="button" onClick={recordReceipt} disabled={loading}>
          Record Receipt
        </button>
      </div>

      {lastCreditInfo ? <p className="allocation-summary">{lastCreditInfo}</p> : null}
      {error ? <p className="error-text">{error}</p> : null}

      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Claim ID</th>
              <th>Txn ID</th>
              <th>Reimburser</th>
              <th>Expected</th>
              <th>Received</th>
              <th>Pending</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {claims.map((claim) => (
              <tr key={claim.id}>
                <td>{claim.id}</td>
                <td>{claim.transaction_id}</td>
                <td>{claim.reimburser_id}</td>
                <td>{toRupees(claim.amount_expected_minor)}</td>
                <td>{toRupees(claim.amount_received_minor)}</td>
                <td>{toRupees(claim.amount_pending_minor)}</td>
                <td>{claim.status}</td>
              </tr>
            ))}
            {claims.length === 0 ? (
              <tr>
                <td colSpan={7}>No reimbursement claims yet.</td>
              </tr>
            ) : null}
          </tbody>
        </table>
      </div>
    </section>
  )
}
