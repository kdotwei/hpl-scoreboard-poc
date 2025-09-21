from fastapi import FastAPI
from app.api.v1.endpoints import ingest, scoreboard # <-- Import the new scoreboard module

app = FastAPI(
    title="HPL Scoreboard Service",
    description="API for the HPL Scoreboard service, based on proposal v1.",
    version="0.3.0" # <-- Bump version
)

# Ingest API router
app.include_router(ingest.router, prefix="/api/v1/ingest/hpl", tags=["Ingest"])

# NEW: Scoreboard Query API router
app.include_router(scoreboard.router, prefix="/api/v1/scoreboard", tags=["Scoreboard"])

@app.get("/", tags=["Status"])
async def read_root():
    return {"status": "HPL Scoreboard API is running"}