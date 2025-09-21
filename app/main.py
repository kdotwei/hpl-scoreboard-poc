from fastapi import FastAPI
from app.api.v1.endpoints import ingest

# 1. 建立 FastAPI App 實體
app = FastAPI(
    title="HPL Scoreboard Service",
    description="API for the HPL Scoreboard service, based on proposal v1.",
    version="0.2.0"
)

# 2. 將 ingest.py 檔案中定義的 router 掛載進來
#    所有在 ingest.router 裡的路由，都會自動加上 /api/v1/ingest/hpl 的前綴
app.include_router(ingest.router, prefix="/api/v1/ingest/hpl", tags=["Ingest"])

# 3. 定義一個簡單的根路由，用來檢查服務是否正常運行
@app.get("/", tags=["Status"])
async def read_root():
    return {"status": "HPL Scoreboard API is running"}