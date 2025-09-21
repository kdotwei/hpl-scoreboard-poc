import pytest
from typing import Generator
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.base import Base
from app.main import app
from app.api.v1.endpoints.ingest import get_db

# ===================================================================
# == THIS IS THE MOST IMPORTANT LINE. IT TELLS SQLALCHEMY ABOUT YOUR TABLES. ==
from app.models import hpl
# ===================================================================

# --- 1. Set up the test database (In-memory SQLite) ---
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


# --- 2. Pytest Fixture: Set up the database session ---
@pytest.fixture(scope="function")
def db_session() -> Generator:
    # Diagnostic print to see what tables SQLAlchemy knows about
    print(f"Tables in metadata before create_all: {Base.metadata.tables.keys()}")
    
    # This command uses the imported models to create the tables
    Base.metadata.create_all(bind=engine)
    
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)

# --- 3. Pytest Fixture: Set up the TestClient ---
@pytest.fixture(scope="function")
def client(db_session: Generator) -> Generator:
    def override_get_db():
        try:
            yield db_session
        finally:
            db_session.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()