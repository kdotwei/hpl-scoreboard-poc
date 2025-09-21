from sqlalchemy.orm import Session
from app.models import hpl as models
from app.schemas import hpl as schemas
from datetime import datetime

def create_hpl_submission(db: Session, payload: schemas.IngestPayload, cluster_id: str):
    # Create the Job record
    db_job = models.Job(
        cluster_id=cluster_id,
        job_id=payload.job.job_id,
        username=payload.job.user,
        partition=payload.job.partition,
        nodelist=payload.job.nodelist,
        start_ts=datetime.fromisoformat(payload.job.start_time.replace('Z', '+00:00')),
        end_ts=datetime.fromisoformat(payload.job.end_time.replace('Z', '+00:00')),
    )

    # Create the associated Run record
    db_run = models.Run(
        job=db_job, # Automatically links via relationship
        binary_sha256=payload.env.binary_sha256,
        hpl_dat_sha256=payload.env.hpl_dat_sha256
    )

    # Create the associated HplMetric record
    db_metric = models.HplMetric(
        run=db_run, # Automatically links via relationship
        n_size=payload.hpl.N,
        nb_size=payload.hpl.NB,
        p_grid=payload.hpl.P,
        q_grid=payload.hpl.Q,
        time_sec=payload.hpl.time_sec,
        gflops=payload.hpl.gflops,
        version=payload.hpl.version
    )
    
    # Add all new objects to the session
    db.add(db_job)
    # The related objects (db_run, db_metric) are added via cascade
    
    # Commit the transaction to save to the database
    db.commit()
    
    # Refresh the job object to get the generated ID
    db.refresh(db_job)
    
    return db_job