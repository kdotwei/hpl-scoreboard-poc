from typing import List, Dict, Optional
from pydantic import BaseModel, Field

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