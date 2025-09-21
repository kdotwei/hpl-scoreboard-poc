from sqlalchemy.orm import Session
from sqlalchemy import desc, func
from app.models import hpl as models
from app.schemas import hpl as schemas
from datetime import datetime
from typing import Optional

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

def get_scoreboard(
    db: Session, 
    cluster: Optional[str] = None, 
    partition: Optional[str] = None, 
    limit: int = 100, 
    offset: int = 0
):
    # Start with a base query joining the necessary tables
    query = db.query(
        models.Job, 
        models.Run, 
        models.HplMetric
    ).join(
        models.Run, models.Job.id == models.Run.job_id_fk
    ).join(
        models.HplMetric, models.Run.id == models.HplMetric.run_id_fk
    )

    # Apply filters based on query parameters
    if cluster:
        query = query.filter(models.Job.cluster_id == cluster)
    if partition:
        query = query.filter(models.Job.partition == partition)

    # Get the total count of entries that match the filters *before* pagination
    total_entries = query.count()

    # Apply ordering and pagination
    results = query.order_by(
        desc(models.HplMetric.gflops)
    ).limit(limit).offset(offset).all()

    # Format the results into our Pydantic schema
    ranked_entries = []
    for rank, (job, run, metric) in enumerate(results, start=offset + 1):
        entry = schemas.ScoreboardEntry(
            rank=rank,
            job_info=schemas.ScoreboardJobInfo(
                username=job.username,
                partition=job.partition,
                job_id=job.job_id,
                end_ts=job.end_ts
            ),
            hpl_metric=schemas.ScoreboardHplMetric(
                gflops=metric.gflops,
                time_sec=metric.time_sec,
                N=metric.n_size,
                NB=metric.nb_size,
                P=metric.p_grid,
                Q=metric.q_grid
            )
        )
        ranked_entries.append(entry)

    return schemas.ScoreboardResponse(total_entries=total_entries, entries=ranked_entries)