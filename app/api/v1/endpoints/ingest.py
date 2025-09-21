from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.schemas import hpl as schemas
from app.crud import crud_hpl
from app.security import verify_hmac
from app.db.session import SessionLocal

router = APIRouter()

# Dependency to get a DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post(
    "", # The path is now relative to the router prefix
    summary="Ingest HPL benchmark result from a trusted cluster",
)
async def ingest_hpl_result(
    payload: schemas.IngestPayload,
    cluster_id: str = Depends(verify_hmac),
    db: Session = Depends(get_db)
):
    """
    Receives, validates, and stores HPL run data.
    """
    crud_hpl.create_hpl_submission(db=db, payload=payload, cluster_id=cluster_id)
    return {
        "status": "success",
        "message": "HPL result successfully stored",
        "job_id": payload.job.job_id
    }