from fastapi import FastAPI
from app.config import settings
from app.database import engine, Base
from app.twilio_routes import router as twilio_router
from app.vapi_routes import router as vapi_router

app = FastAPI(
    title="OmniCorp Intelligent Voice Reception Engine",
    version="2026.1.0",
    description="High-frequency agentic pipeline orchestrating production telephony services over OpenAI Realtime and Vapi interfaces."
)

app.include_router(twilio_router)
app.include_router(vapi_router)

@app.on_event("startup")
async def on_startup():
    # Production setups should migrate schemas via Alembic.
    # Initializing inline to ensure runtime stability on immediate local startup.
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

@app.get("/health")
def health_check():
    return {"status": "operational", "engine": "FastAPI + OpenAI Realtime GA"}