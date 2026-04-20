import { useMemo, useState } from 'react'

const API_BASE = 'http://localhost:8000'

type ParticipantDraft = {
  name: string
  isYou: boolean
  share: string
  contribution: string
  preBalanceOverride: string
  overrideReason: string
}

type SharedExpenseSummary = {
  collectible_minor: number
  intrinsic_expense_minor: number
  effective_burden_minor: number
}

type SharedParticipant = {
  id: number
  name: string
  is_you: boolean
  share_minor: number
  contribution_minor: number
  pre_balance_minor: number
  event_cash_in_minor: number
  post_balance_minor: number
}

export type SharedExpenseResult = {
  id: number
  title: string
  total_amount_minor: number
  summary: SharedExpenseSummary
  participants: SharedParticipant[]
}

type Props = {
  onCreated: (result: SharedExpenseResult) => void
}

function toMinorUnits(value: string): number {
  if (!value) {
    return 0
  }

  return Math.round(Number(value) * 100)
}

function toRupees(minor: number): string {
  return (minor / 100).toFixed(2)
}

function emptyParticipant(isYou: boolean): ParticipantDraft {
  return {
    name: isYou ? 'You' : '',
    isYou,
    share: '',
    contribution: '',
    preBalanceOverride: '',
    overrideReason: '',
  }
}

export function SharedExpenseForm({ onCreated }: Props) {
  const [title, setTitle] = useState('Dinner')
  const [totalAmount, setTotalAmount] = useState('1000')
  const [eventTime, setEventTime] = useState('')
  const [participants, setParticipants] = useState<ParticipantDraft[]>([
    emptyParticipant(true),
    emptyParticipant(false),
  ])
  const [error, setError] = useState<string | null>(null)
  const [saving, setSaving] = useState(false)

  const liveSummary = useMemo(() => {
    const participantMath = participants.map((participant) => {
      const shareMinor = toMinorUnits(participant.share)
      const contributionMinor = toMinorUnits(participant.contribution)
      const preBalanceMinor = participant.preBalanceOverride ? toMinorUnits(participant.preBalanceOverride) : 0
      const postBalanceMinor = preBalanceMinor + (shareMinor - contributionMinor)
      const eventCashInMinor = participant.isYou ? 0 : Math.max(0, postBalanceMinor) - Math.max(0, preBalanceMinor)
      return {
        ...participant,
        shareMinor,
        contributionMinor,
        preBalanceMinor,
        postBalanceMinor,
        eventCashInMinor,
      }
    })

    const you = participantMath.find((participant) => participant.isYou)
    const collectibleMinor = participantMath.reduce((sum, participant) => sum + participant.eventCashInMinor, 0)
    const intrinsicMinor = you?.shareMinor ?? 0
    const effectiveMinor = (you?.contributionMinor ?? 0) - collectibleMinor
    const sharesTotal = participantMath.reduce((sum, participant) => sum + participant.shareMinor, 0)
    const contributionsTotal = participantMath.reduce((sum, participant) => sum + participant.contributionMinor, 0)

    return {
      collectibleMinor,
      intrinsicMinor,
      effectiveMinor,
      sharesTotal,
      contributionsTotal,
      requiredTotal: toMinorUnits(totalAmount),
    }
  }, [participants, totalAmount])

  function updateParticipant(index: number, patch: Partial<ParticipantDraft>) {
    setParticipants((current) => {
      const next = [...current]
      next[index] = { ...next[index], ...patch }
      return next
    })
  }

  async function submitSharedExpense() {
    setError(null)
    setSaving(true)

    try {
      const payload = {
        title,
        total_amount_minor: toMinorUnits(totalAmount),
        event_time: eventTime ? new Date(eventTime).toISOString() : new Date().toISOString(),
        participants: participants.map((participant) => {
          const base = {
            name: participant.name,
            is_you: participant.isYou,
            share_minor: toMinorUnits(participant.share),
            contribution_minor: toMinorUnits(participant.contribution),
          }
          if (participant.preBalanceOverride) {
            return {
              ...base,
              pre_balance_override_minor: toMinorUnits(participant.preBalanceOverride),
              override_reason: participant.overrideReason,
            }
          }
          return base
        }),
      }

      const response = await fetch(`${API_BASE}/shared-expenses`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      })

      if (!response.ok) {
        const body = await response.json()
        throw new Error(body.detail ?? 'Unable to create shared expense.')
      }

      const result = (await response.json()) as SharedExpenseResult
      onCreated(result)
    } catch (submitError) {
      setError(submitError instanceof Error ? submitError.message : 'Unable to create shared expense.')
    } finally {
      setSaving(false)
    }
  }

  return (
    <section className="card card-wide">
      <h2>New Shared Expense</h2>
      <div className="field-grid">
        <label>
          Title
          <input value={title} onChange={(event) => setTitle(event.target.value)} />
        </label>
        <label>
          Total Amount (INR)
          <input
            value={totalAmount}
            onChange={(event) => setTotalAmount(event.target.value)}
            type="number"
            min="0"
            step="0.01"
          />
        </label>
        <label>
          Event Time
          <input value={eventTime} onChange={(event) => setEventTime(event.target.value)} type="datetime-local" />
        </label>
      </div>

      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Name</th>
              <th>You?</th>
              <th>Share (INR)</th>
              <th>Contribution (INR)</th>
              <th>Pre-Balance Override (INR)</th>
              <th>Override Reason</th>
            </tr>
          </thead>
          <tbody>
            {participants.map((participant, index) => (
              <tr key={`participant-${index}`}>
                <td>
                  <input
                    value={participant.name}
                    onChange={(event) => updateParticipant(index, { name: event.target.value })}
                    placeholder="Name"
                  />
                </td>
                <td>
                  <input
                    type="checkbox"
                    checked={participant.isYou}
                    onChange={(event) =>
                      setParticipants((current) =>
                        current.map((row, rowIndex) => ({
                          ...row,
                          isYou: rowIndex === index ? event.target.checked : false,
                          name:
                            rowIndex === index
                              ? event.target.checked
                                ? 'You'
                                : row.name
                              : row.name,
                        }))
                      )
                    }
                  />
                </td>
                <td>
                  <input
                    value={participant.share}
                    onChange={(event) => updateParticipant(index, { share: event.target.value })}
                    type="number"
                    min="0"
                    step="0.01"
                  />
                </td>
                <td>
                  <input
                    value={participant.contribution}
                    onChange={(event) => updateParticipant(index, { contribution: event.target.value })}
                    type="number"
                    min="0"
                    step="0.01"
                  />
                </td>
                <td>
                  <input
                    value={participant.preBalanceOverride}
                    onChange={(event) => updateParticipant(index, { preBalanceOverride: event.target.value })}
                    type="number"
                    step="0.01"
                  />
                </td>
                <td>
                  <input
                    value={participant.overrideReason}
                    onChange={(event) => updateParticipant(index, { overrideReason: event.target.value })}
                  />
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="action-row">
        <button type="button" onClick={() => setParticipants((current) => [...current, emptyParticipant(false)])}>
          + Add Person
        </button>
      </div>

      <div className="summary-grid">
        <p>Shares total: {toRupees(liveSummary.sharesTotal)} INR</p>
        <p>Contributions total: {toRupees(liveSummary.contributionsTotal)} INR</p>
        <p>Required total: {toRupees(liveSummary.requiredTotal)} INR</p>
        <p>Live collectible: {toRupees(liveSummary.collectibleMinor)} INR</p>
        <p>Live intrinsic: {toRupees(liveSummary.intrinsicMinor)} INR</p>
        <p>Live effective burden: {toRupees(liveSummary.effectiveMinor)} INR</p>
      </div>

      {error ? <p className="error-text">{error}</p> : null}

      <div className="action-row">
        <button type="button" onClick={submitSharedExpense} disabled={saving}>
          Save Shared Expense
        </button>
      </div>
    </section>
  )
}
