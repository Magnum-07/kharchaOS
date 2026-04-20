from fastapi import APIRouter, Depends, Query
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.reporting import (
    ClosePeriodOut,
    ClosePeriodPayload,
    DashboardReportOut,
    ExplainNumberOut,
    MonthlyReportOut,
)
from app.services.recompute_service import close_reporting_period, is_period_closed, month_total_personal_minor
from app.services.reporting_service import dashboard_metrics, explain_transaction

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/monthly", response_model=MonthlyReportOut)
def monthly_report(
    month: str = Query(..., pattern=r"^\d{4}-\d{2}$"),
    db: Session = Depends(get_db),
) -> MonthlyReportOut:
    total = month_total_personal_minor(db, month)
    return MonthlyReportOut(
        month=month,
        total_personal_amount_minor=total,
        closed=is_period_closed(db, month),
    )


@router.post("/periods/close", response_model=ClosePeriodOut)
def close_period(payload: ClosePeriodPayload, db: Session = Depends(get_db)) -> ClosePeriodOut:
    period = close_reporting_period(db, payload.month)
    return ClosePeriodOut(month=period.month, closed=period.closed)


@router.get("/dashboard", response_model=DashboardReportOut)
def dashboard_report(
    month: str = Query(..., pattern=r"^\d{4}-\d{2}$"),
    db: Session = Depends(get_db),
) -> DashboardReportOut:
    return DashboardReportOut(**dashboard_metrics(db, month))


@router.get("/transactions/{transaction_id}/explain", response_model=ExplainNumberOut)
def explain_transaction_numbers(transaction_id: int, db: Session = Depends(get_db)) -> ExplainNumberOut:
    try:
        return ExplainNumberOut(**explain_transaction(db, transaction_id))
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
