import { useState } from 'react'

const API_BASE = 'http://localhost:8000'

type RevisionRecord = {
  id: number
  entity_type: string
  entity_id: number
  reason: string | null
  before: Record<string, unknown>
  after: Record<string, unknown>
  created_at: string
}

type Props = {
  defaultEntityType?: string
}

function formatValue(value: unknown): string {
  if (value === null || value === undefined) {
    return '-'
  }
  if (typeof value === 'object') {
    return JSON.stringify(value)
  }
  return String(value)
}

export function RevisionTimeline({ defaultEntityType = 'transaction' }: Props) {
  const [entityType, setEntityType] = useState(defaultEntityType)
  const [entityId, setEntityId] = useState('')
  const [revisions, setRevisions] = useState<RevisionRecord[]>([])
  const [error, setError] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)

  async function fetchRevisions() {
    setError(null)
    setLoading(true)

    try {
      const response = await fetch(
        `${API_BASE}/revisions?entity_type=${encodeURIComponent(entityType)}&entity_id=${encodeURIComponent(entityId)}`
      )
      if (!response.ok) {
        throw new Error('Unable to fetch revision timeline.')
      }
      const data = (await response.json()) as RevisionRecord[]
      setRevisions(data)
    } catch (fetchError) {
      setError(fetchError instanceof Error ? fetchError.message : 'Unable to fetch revision timeline.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <section className="card card-wide">
      <h2>Revision Timeline</h2>
      <div className="field-grid">
        <label>
          Entity Type
          <input value={entityType} onChange={(event) => setEntityType(event.target.value)} />
        </label>
        <label>
          Entity ID
          <input value={entityId} onChange={(event) => setEntityId(event.target.value)} type="number" min="1" />
        </label>
      </div>

      <div className="action-row">
        <button type="button" onClick={fetchRevisions} disabled={loading || !entityId}>
          Load Revisions
        </button>
      </div>

      {error ? <p className="error-text">{error}</p> : null}

      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Revision ID</th>
              <th>Timestamp</th>
              <th>Reason</th>
              <th>Before Amount</th>
              <th>After Amount</th>
              <th>Before Event Time</th>
              <th>After Event Time</th>
            </tr>
          </thead>
          <tbody>
            {revisions.map((revision) => (
              <tr key={revision.id}>
                <td>{revision.id}</td>
                <td>{new Date(revision.created_at).toLocaleString()}</td>
                <td>{revision.reason ?? '-'}</td>
                <td>{formatValue(revision.before.amount_minor)}</td>
                <td>{formatValue(revision.after.amount_minor)}</td>
                <td>{formatValue(revision.before.event_time)}</td>
                <td>{formatValue(revision.after.event_time)}</td>
              </tr>
            ))}
            {revisions.length === 0 ? (
              <tr>
                <td colSpan={7}>No revisions found for this entity.</td>
              </tr>
            ) : null}
          </tbody>
        </table>
      </div>
    </section>
  )
}
