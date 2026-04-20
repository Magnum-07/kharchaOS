from fastapi import FastAPI

from app.api.allocations import router as allocation_router
from app.api.reimbursements import router as reimbursement_router
from app.api.reports import router as report_router
from app.api.revisions import router as revision_router
from app.api.shared_expenses import router as shared_expense_router
from app.api.transactions import router as transaction_router
from app.core.config import get_settings
from app.db.session import engine
from app.models import Base


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title=settings.app_name)

    Base.metadata.create_all(bind=engine)

    @app.get("/health", tags=["system"])
    def health() -> dict[str, str]:
        return {"status": "ok"}

    app.include_router(transaction_router)
    app.include_router(allocation_router)
    app.include_router(shared_expense_router)
    app.include_router(reimbursement_router)
    app.include_router(revision_router)
    app.include_router(report_router)

    return app


app = create_app()
