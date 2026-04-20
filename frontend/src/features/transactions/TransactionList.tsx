import { useEffect, useState } from 'react'

const API_BASE = 'http://localhost:8000'

export type Transaction = {
  id: number
  amount_minor: number | null
  account_id: string | null
  category: string | null
  merchant: string | null
  state: string
}

type Props = {
  refreshSignal: number
  onStartAllocation: (transaction: Transaction) => void
}

export function TransactionList({ refreshSignal, onStartAllocation }: Props) {
  const [items, setItems] = useState<Transaction[]>([])
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let isMounted = true

    async function load() {
      try {
        setError(null)
        const response = await fetch(`${API_BASE}/transactions`)
        if (!response.ok) {
          throw new Error('Unable to fetch transactions.')
        }

        const data = (await response.json()) as Transaction[]
        if (isMounted) {
          setItems(data)
        }
      } catch (loadError) {
        if (isMounted) {
          setError(loadError instanceof Error ? loadError.message : 'Failed to load transactions.')
        }
      }
    }

    void load()

    return () => {
      isMounted = false
    }
  }, [refreshSignal])

  return (
    <section className="card card-wide">
      <h2>Transactions</h2>
      {error ? <p className="error-text">{error}</p> : null}

      {items.some((item) => item.state === 'posted_pending_allocation') ? (
        <p className="pending-banner">
          Some posted transactions are pending allocation. They currently count fully as personal.
        </p>
      ) : null}

      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Merchant</th>
              <th>Category</th>
              <th>Account</th>
              <th>Amount (INR)</th>
              <th>State</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {items.map((item) => (
              <tr key={item.id}>
                <td>{item.id}</td>
                <td>{item.merchant ?? '-'}</td>
                <td>{item.category ?? '-'}</td>
                <td>{item.account_id ?? '-'}</td>
                <td>{item.amount_minor ? (item.amount_minor / 100).toFixed(2) : '-'}</td>
                <td>{item.state}</td>
                <td>
                  {item.state === 'posted_pending_allocation' ? (
                    <button
                      type="button"
                      className="link-button"
                      onClick={() => onStartAllocation(item)}
                    >
                      Allocate
                    </button>
                  ) : (
                    '-'
                  )}
                </td>
              </tr>
            ))}
            {items.length === 0 ? (
              <tr>
                <td colSpan={7}>No transactions yet.</td>
              </tr>
            ) : null}
          </tbody>
        </table>
      </div>
    </section>
  )
}
