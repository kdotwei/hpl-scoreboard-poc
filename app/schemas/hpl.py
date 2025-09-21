from typing import List, Dict, Optional
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime

class JobInfo(BaseModel):
    job_id: str
    user: str
    partition: str
    nodelist: str
    start_time: str
    end_time: str

class EnvironmentInfo(BaseModel):
    modules: Optional[List[str]] = []
    vars: Optional[Dict[str, str]] = {}
    binary_sha256: Optional[str] = None
    hpl_dat_sha256: Optional[str] = None

class HPLResult(BaseModel):
    N: int
    NB: int
    P: int
    Q: int
    time_sec: float
    gflops: float
    version: Optional[str] = None

class IngestPayload(BaseModel):
    job: JobInfo
    env: EnvironmentInfo
    hpl: HPLResult
    stdout_tail: Optional[str] = None
    nonce: str
    ts: int

class ScoreboardJobInfo(BaseModel):
    """Defines the job-related fields for a scoreboard entry."""
    username: str
    partition: str
    job_id: str
    end_ts: datetime

class ScoreboardHplMetric(BaseModel):
    """Defines the HPL metric fields for a scoreboard entry."""
    gflops: float
    time_sec: float
    N: int
    NB: int
    P: int
    Q: int

class ScoreboardEntry(BaseModel):
    """Represents a single entry on the scoreboard."""
    # This is the new, modern way to configure the model
    model_config = ConfigDict(from_attributes=True) # <-- 2. Replace 'class Config' with this line

    rank: int
    job_info: ScoreboardJobInfo
    hpl_metric: ScoreboardHplMetric

class ScoreboardResponse(BaseModel):
    """The complete response model for the scoreboard endpoint."""
    total_entries: int
    entries: List[ScoreboardEntry]