import { useState } from 'react'

type Props = {
  onSaved: () => void
}

const API_BASE = 'http://localhost:8000'

function toMinorUnits(value: string): number | undefined {
  if (!value) {
    return undefined
  }

  return Math.round(Number(value) * 100)
}

function compact<T extends object>(payload: T): Partial<T> {
  const entries = Object.entries(payload).filter(([, value]) => value !== '' && value !== undefined)
  return Object.fromEntries(entries) as Partial<T>
}

export function TransactionForm({ onSaved }: Props) {
  const [amount, setAmount] = useState('')
  const [accountId, setAccountId] = useState('')
  const [category, setCategory] = useState('')
  const [eventTime, setEventTime] = useState('')
  const [merchant, setMerchant] = useState('')
  const [notes, setNotes] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)

  async function submit(postNow: boolean) {
    setError(null)
    setLoading(true)

    try {
      const basePayload = compact({
        amount_minor: toMinorUnits(amount),
        account_id: accountId,
        category,
        event_time: eventTime || undefined,
        merchant,
        notes,
      })

      const draftResponse = await fetch(`${API_BASE}/transactions/draft`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(basePayload),
      })

      if (!draftResponse.ok) {
        throw new Error('Unable to save draft.')
      }

      const draft = await draftResponse.json()

      if (postNow) {
        const postResponse = await fetch(`${API_BASE}/transactions/${draft.id}/post`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(basePayload),
        })

        if (!postResponse.ok) {
          const postBody = await postResponse.json()
          throw new Error(postBody.detail ?? 'Unable to post transaction.')
        }
      }

      setAmount('')
      setAccountId('')
      setCategory('')
      setEventTime('')
      setMerchant('')
      setNotes('')
      onSaved()
    } catch (submitError) {
      setError(submitError instanceof Error ? submitError.message : 'Something went wrong.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <section className="card card-wide">
      <h2>Add Transaction</h2>
      <div className="field-grid">
        <label>
          Amount (INR)
          <input
            value={amount}
            onChange={(event) => setAmount(event.target.value)}
            placeholder="e.g. 280.50"
            type="number"
            min="0"
            step="0.01"
          />
        </label>

        <label>
          Account ID
          <input
            value={accountId}
            onChange={(event) => setAccountId(event.target.value)}
            placeholder="hdfc_cc_01"
          />
        </label>

        <label>
          Category
          <input
            value={category}
            onChange={(event) => setCategory(event.target.value)}
            placeholder="Food"
          />
        </label>

        <label>
          Event Time
          <input
            value={eventTime}
            onChange={(event) => setEventTime(event.target.value)}
            type="datetime-local"
          />
        </label>

        <label>
          Merchant
          <input
            value={merchant}
            onChange={(event) => setMerchant(event.target.value)}
            placeholder="Blinkit"
          />
        </label>

        <label>
          Notes
          <input
            value={notes}
            onChange={(event) => setNotes(event.target.value)}
            placeholder="Office groceries"
          />
        </label>
      </div>

      {error ? <p className="error-text">{error}</p> : null}

      <div className="action-row">
        <button type="button" onClick={() => submit(false)} disabled={loading}>
          Save as Draft
        </button>
        <button type="button" onClick={() => submit(true)} disabled={loading}>
          Post now
        </button>
      </div>
    </section>
  )
}
