import { useMemo, useState } from 'react'

const API_BASE = 'http://localhost:8000'

type Props = {
  transactionId: number
  totalAmountMinor: number
  onSaved: () => void
  onCancel: () => void
}

function toMinorUnits(value: string): number {
  if (!value) {
    return 0
  }

  return Math.round(Number(value) * 100)
}

export function AllocationEditor({ transactionId, totalAmountMinor, onSaved, onCancel }: Props) {
  const [personal, setPersonal] = useState('')
  const [shared, setShared] = useState('')
  const [reimbursable, setReimbursable] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [saving, setSaving] = useState(false)

  const totalInputMinor = useMemo(() => {
    return toMinorUnits(personal) + toMinorUnits(shared) + toMinorUnits(reimbursable)
  }, [personal, reimbursable, shared])

  async function saveAllocation() {
    setError(null)

    if (totalInputMinor !== totalAmountMinor) {
      setError('Component total must match transaction amount before saving.')
      return
    }

    const components = [
      { kind: 'personal', amount_minor: toMinorUnits(personal) },
      { kind: 'shared', amount_minor: toMinorUnits(shared) },
      { kind: 'reimbursable', amount_minor: toMinorUnits(reimbursable) },
    ].filter((component) => component.amount_minor > 0)

    if (components.length === 0) {
      setError('Add at least one allocation component.')
      return
    }

    setSaving(true)
    try {
      const response = await fetch(`${API_BASE}/transactions/${transactionId}/allocation`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ components }),
      })

      if (!response.ok) {
        const body = await response.json()
        throw new Error(body.detail ?? 'Unable to save allocation.')
      }

      onSaved()
    } catch (saveError) {
      setError(saveError instanceof Error ? saveError.message : 'Unable to save allocation.')
    } finally {
      setSaving(false)
    }
  }

  return (
    <section className="card card-wide">
      <h2>Allocation Editor</h2>
      <p>
        Transaction #{transactionId} pending allocation. Split the amount to move state to posted_allocated.
      </p>

      <div className="field-grid allocation-grid">
        <label>
          Personal (INR)
          <input value={personal} onChange={(event) => setPersonal(event.target.value)} type="number" min="0" step="0.01" />
        </label>

        <label>
          Shared (INR)
          <input value={shared} onChange={(event) => setShared(event.target.value)} type="number" min="0" step="0.01" />
        </label>

        <label>
          Reimbursable (INR)
          <input
            value={reimbursable}
            onChange={(event) => setReimbursable(event.target.value)}
            type="number"
            min="0"
            step="0.01"
          />
        </label>
      </div>

      <p className="allocation-summary">
        Entered: {(totalInputMinor / 100).toFixed(2)} / Required: {(totalAmountMinor / 100).toFixed(2)}
      </p>

      {error ? <p className="error-text">{error}</p> : null}

      <div className="action-row">
        <button type="button" onClick={onCancel} disabled={saving}>
          Cancel
        </button>
        <button type="button" onClick={saveAllocation} disabled={saving}>
          Save Allocation
        </button>
      </div>
    </section>
  )
}
