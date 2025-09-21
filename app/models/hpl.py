from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base import Base

class Job(Base):
    __tablename__ = "jobs"
    id = Column(Integer, primary_key=True, index=True)
    cluster_id = Column(String, index=True, nullable=False)
    job_id = Column(String, index=True, nullable=False)
    username = Column(String, index=True, nullable=False)
    partition = Column(String)
    nodelist = Column(String)
    start_ts = Column(DateTime(timezone=True))
    end_ts = Column(DateTime(timezone=True))
    
    run = relationship("Run", back_populates="job", uselist=False, cascade="all, delete-orphan")

class Run(Base):
    __tablename__ = "runs"
    id = Column(Integer, primary_key=True, index=True)
    job_id_fk = Column(Integer, ForeignKey("jobs.id"), nullable=False, unique=True)
    is_valid = Column(String, default="pending", index=True) # pending, valid, invalid
    reason = Column(Text, nullable=True)
    binary_sha256 = Column(String, nullable=True)
    hpl_dat_sha256 = Column(String, nullable=True)
    submitted_at = Column(DateTime(timezone=True), server_default=func.now())
    
    job = relationship("Job", back_populates="run")
    hpl_metric = relationship("HplMetric", back_populates="run", uselist=False, cascade="all, delete-orphan")

class HplMetric(Base):
    __tablename__ = "hpl_metrics"
    id = Column(Integer, primary_key=True, index=True)
    run_id_fk = Column(Integer, ForeignKey("runs.id"), nullable=False, unique=True)
    n_size = Column(Integer)
    nb_size = Column(Integer)
    p_grid = Column(Integer)
    q_grid = Column(Integer)
    time_sec = Column(Float)
    gflops = Column(Float, index=True)
    version = Column(String, nullable=True)
    
    run = relationship("Run", back_populates="hpl_metric")