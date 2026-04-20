export type TransactionFixture = {
  amount_minor: number
  account_id: string
  category: string
  event_time: string
  merchant: string
  notes?: string
}

export type SharedFixture = {
  title: string
  total_amount_minor: number
  event_time: string
  participants: Array<{
    name: string
    is_you: boolean
    share_minor: number
    contribution_minor: number
    pre_balance_override_minor?: number
    override_reason?: string
  }>
}

export type ReimbursementFixture = {
  reimburser_id: string
  expected_minor: number
  received_minor: number
}

export const transactionFixtures: TransactionFixture[] = [
  {
    amount_minor: 100000,
    account_id: 'hdfc_cc_01',
    category: 'Groceries',
    event_time: '2026-04-01T19:30:00+05:30',
    merchant: 'Blinkit',
    notes: 'mixed personal/shared/reimbursable case',
  },
  {
    amount_minor: 1500000,
    account_id: 'icici_bank_01',
    category: 'Rent',
    event_time: '2026-04-01T09:00:00+05:30',
    merchant: 'Monthly Rent',
  },
  {
    amount_minor: 32000,
    account_id: 'upi_hdfc_01',
    category: 'Cab',
    event_time: '2026-04-02T08:20:00+05:30',
    merchant: 'Uber',
  },
]

export const sharedFixtures: SharedFixture[] = [
  {
    title: 'Dinner at Foo Bar',
    total_amount_minor: 100000,
    event_time: '2026-04-05T21:00:00+05:30',
    participants: [
      { name: 'You', is_you: true, share_minor: 20000, contribution_minor: 100000 },
      { name: 'Rahul', is_you: false, share_minor: 20000, contribution_minor: 0, pre_balance_override_minor: -20000, override_reason: 'pre-settled debt' },
      { name: 'Aman', is_you: false, share_minor: 20000, contribution_minor: 0 },
      { name: 'Neha', is_you: false, share_minor: 20000, contribution_minor: 0 },
      { name: 'Sid', is_you: false, share_minor: 20000, contribution_minor: 0 },
    ],
  },
]

export const reimbursementFixtures: ReimbursementFixture[] = [
  {
    reimburser_id: 'company_finance',
    expected_minor: 80000,
    received_minor: 50000,
  },
  {
    reimburser_id: 'rahul',
    expected_minor: 60000,
    received_minor: 100000,
  },
]
