from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware # <-- 1. Import CORS Middleware
from app.api.v1.endpoints import ingest, scoreboard

app = FastAPI(
    title="HPL Scoreboard Service",
    description="API for the HPL Scoreboard service, based on proposal v1.",
    version="0.3.0"
)

# --- 2. Add CORS Middleware ---
# Define the origins that are allowed to connect.
# For development, we allow the default Vite port.
# For production, you should restrict this to your actual frontend domain.
origins = [
    "http://localhost:5173", # Default Vite dev server port
    "http://localhost:3000", # Common React dev server port
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"], # Allow all methods
    allow_headers=["*"], # Allow all headers
)

# --- Routers ---
app.include_router(ingest.router, prefix="/api/v1/ingest/hpl", tags=["Ingest"])
app.include_router(scoreboard.router, prefix="/api/v1/scoreboard", tags=["Scoreboard"])

@app.get("/", tags=["Status"])
async def read_root():
    return {"status": "HPL Scoreboard API is running"}