from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.schemas import hpl as schemas
from app.crud import crud_hpl
from app.api.v1.endpoints.ingest import get_db # Reuse the get_db dependency

router = APIRouter()

@router.get(
    "", # Path is relative to the router prefix
    response_model=schemas.ScoreboardResponse,
    summary="Get HPL scoreboard rankings"
)
def read_scoreboard(
    cluster: Optional[str] = Query(None, description="Filter by cluster ID (e.g., 'nycu-hpc')"),
    partition: Optional[str] = Query(None, description="Filter by Slurm partition (e.g., 'teaching')"),
    limit: int = Query(100, ge=1, le=1000, description="Number of results to return"),
    offset: int = Query(0, ge=0, description="Offset for pagination"),
    db: Session = Depends(get_db)
):
    """
    Retrieve a paginated and ranked list of HPL benchmark results.
    - Results are ordered by GFLOPS (descending).
    - Can be filtered by `cluster` and `partition`.
    """
    scoreboard_data = crud_hpl.get_scoreboard(
        db=db, cluster=cluster, partition=partition, limit=limit, offset=offset
    )
    return scoreboard_data