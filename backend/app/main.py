from datetime import datetime, timezone
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(
    title = "Personal Life Management Agent",
    description = "An AI-powered personal productivity assitant",
    version = "0.1.0"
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