import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.crud import crud_hpl
from app.schemas import hpl as schemas
from datetime import datetime

# Helper function to add test data
def create_test_submission(db: Session, job_id: str, gflops: float, cluster: str, partition: str):
    payload = schemas.IngestPayload(
        job=schemas.JobInfo(
            job_id=job_id, user=f"user_{job_id}", partition=partition, nodelist="node01",
            start_time="2025-01-01T12:00:00Z", end_time="2025-01-01T12:05:00Z"
        ),
        env={},
        hpl=schemas.HPLResult(
            N=1, NB=1, P=1, Q=1, time_sec=10, gflops=gflops
        ),
        nonce="test", ts=int(datetime.now().timestamp())
    )
    crud_hpl.create_hpl_submission(db=db, payload=payload, cluster_id=cluster)

def test_read_scoreboard_empty(client: TestClient):
    """Test response when the database is empty."""
    response = client.get("/api/v1/scoreboard")
    assert response.status_code == 200
    data = response.json()
    assert data["total_entries"] == 0
    assert data["entries"] == []

def test_read_scoreboard_with_data(client: TestClient, db_session: Session):
    """Test basic scoreboard retrieval and ranking."""
    # Add data out of order to test sorting
    create_test_submission(db_session, "101", 200.0, "c1", "p1")
    create_test_submission(db_session, "102", 300.0, "c1", "p1")
    create_test_submission(db_session, "103", 100.0, "c1", "p1")

    response = client.get("/api/v1/scoreboard")
    assert response.status_code == 200
    data = response.json()

    assert data["total_entries"] == 3
    assert len(data["entries"]) == 3
    # Check if results are ranked correctly by gflops
    assert data["entries"][0]["rank"] == 1
    assert data["entries"][0]["hpl_metric"]["gflops"] == 300.0
    assert data["entries"][1]["rank"] == 2
    assert data["entries"][1]["hpl_metric"]["gflops"] == 200.0
    assert data["entries"][2]["rank"] == 3
    assert data["entries"][2]["hpl_metric"]["gflops"] == 100.0

def test_scoreboard_filtering(client: TestClient, db_session: Session):
    """Test filtering by cluster and partition."""
    create_test_submission(db_session, "201", 500.0, "cluster-A", "partition-X")
    create_test_submission(db_session, "202", 600.0, "cluster-B", "partition-X")
    create_test_submission(db_session, "203", 700.0, "cluster-A", "partition-Y")

    # Filter by cluster
    response = client.get("/api/v1/scoreboard?cluster=cluster-A")
    data = response.json()
    assert data["total_entries"] == 2
    assert {e["job_info"]["job_id"] for e in data["entries"]} == {"201", "203"}

    # Filter by partition
    response = client.get("/api/v1/scoreboard?partition=partition-X")
    data = response.json()
    assert data["total_entries"] == 2
    assert {e["job_info"]["job_id"] for e in data["entries"]} == {"201", "202"}

def test_scoreboard_pagination(client: TestClient, db_session: Session):
    """Test pagination with limit and offset."""
    for i in range(20):
        create_test_submission(db_session, str(300 + i), 1000.0 - i, "c3", "p3")

    # Get first 5 entries
    response = client.get("/api/v1/scoreboard?limit=5")
    data = response.json()
    assert data["total_entries"] == 20
    assert len(data["entries"]) == 5
    assert data["entries"][0]["rank"] == 1
    assert data["entries"][4]["rank"] == 5

    # Get the next 5 entries
    response = client.get("/api/v1/scoreboard?limit=5&offset=5")
    data = response.json()
    assert data["total_entries"] == 20
    assert len(data["entries"]) == 5
    assert data["entries"][0]["rank"] == 6
    assert data["entries"][0]["hpl_metric"]["gflops"] == 1000.0 - 5