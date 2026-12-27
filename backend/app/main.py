from datetime import datetime, timezone
from fastapi import FastAPI
from pydantic import BaseModel
from fastapi import Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.database.session import get_db
from backend.app.api.v1.task import router as task_router
from backend.app.api.v1.conversation import router as conversation_router
from backend.app.api.v1.approval import router as approval_router
app = FastAPI(
    title = "Personal Life Management Agent",
    description = "An AI-powered personal productivity assitant",
    version = "0.1.0"
)
app.include_router(
    approval_router,
    prefix="/api/v1/approvals",
    tags=["Approvals"],
)
app.include_router(
    task_router,
    prefix="/api/v1/tasks",
    tags=["Tasks"],
)

app.include_router(
    conversation_router,
    prefix="/api/v1/conversations",
    tags=["Conversations"],
)

class HealthResponse(BaseModel):
    status: str
    service: str
    timestamp: datetime

@app.get("/", tags=["Home"])
async def root():
    return {
        "message": "Welcome to Personal Life Management Agent"
    }    
@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    return HealthResponse(
        status = "healthy",
        service = 'personal-life-agent',
        timestamp = datetime.now(timezone.utc)
    )


@app.get("/health/db", tags=["Health"])
async def database_health(
    db: AsyncSession = Depends(get_db)
):
    try: 
        result = await db.execute(text("SELECT 1"))
        value = result.scalar_one()
        return {
            "database": "connected",
            "result": value
        }

    except SQLAlchemyError as exc:

        raise HTTPException(
            status_code=503,
            detail = "Database connection failed"
        ) from exc    