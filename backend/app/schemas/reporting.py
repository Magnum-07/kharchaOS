from __future__ import annotations

from pydantic import BaseModel, Field


class MonthlyReportOut(BaseModel):
    month: str
    total_personal_amount_minor: int
    closed: bool


class ClosePeriodPayload(BaseModel):
    month: str = Field(pattern=r"^\d{4}-\d{2}$")


class ClosePeriodOut(BaseModel):
    month: str
    closed: bool


class DashboardReportOut(BaseModel):
    month: str
    paid_amount_minor: int
    intrinsic_expense_minor: int
    effective_burden_minor: int
    expected_reimbursement_minor: int
    received_reimbursement_minor: int
    expected_net_expense_minor: int
    realized_net_expense_minor: int


class ExplainNumberOut(BaseModel):
    transaction_id: int
    paid_amount_minor: int
    intrinsic_expense_minor: int
    effective_burden_minor: int
    expected_reimbursement_minor: int
    received_reimbursement_minor: int
    expected_net_expense_minor: int
    realized_net_expense_minor: int
