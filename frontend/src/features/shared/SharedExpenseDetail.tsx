import type { SharedExpenseResult } from './SharedExpenseForm'

type Props = {
  expense: SharedExpenseResult | null
}

function formatMinorUnits(amountMinor: number): string {
  return (amountMinor / 100).toFixed(2)
}

export function SharedExpenseDetail({ expense }: Props) {
  if (!expense) {
    return (
      <section className="card card-wide">
        <h2>Shared Expense Detail</h2>
        <p>Create a shared expense to view participant-level breakdown.</p>
      </section>
    )
  }

  return (
    <section className="card card-wide">
      <h2>{expense.title}</h2>
      <p>Shared Expense #{expense.id}</p>

      <div className="summary-grid">
        <p>Paid Amount: {formatMinorUnits(expense.total_amount_minor)} INR</p>
        <p>Collectible: {formatMinorUnits(expense.summary.collectible_minor)} INR</p>
        <p>Effective Burden: {formatMinorUnits(expense.summary.effective_burden_minor)} INR</p>
        <p>Intrinsic Expense: {formatMinorUnits(expense.summary.intrinsic_expense_minor)} INR</p>
      </div>

      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Name</th>
              <th>Share</th>
              <th>Contribution</th>
              <th>Pre Balance</th>
              <th>Event Cash-In</th>
              <th>Post Balance</th>
            </tr>
          </thead>
          <tbody>
            {expense.participants.map((participant) => (
              <tr key={participant.id}>
                <td>{participant.name}{participant.is_you ? ' (You)' : ''}</td>
                <td>{formatMinorUnits(participant.share_minor)}</td>
                <td>{formatMinorUnits(participant.contribution_minor)}</td>
                <td>{formatMinorUnits(participant.pre_balance_minor)}</td>
                <td>{formatMinorUnits(participant.event_cash_in_minor)}</td>
                <td>{formatMinorUnits(participant.post_balance_minor)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  )
}
