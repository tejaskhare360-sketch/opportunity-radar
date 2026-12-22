from fastapi import APIRouter, BackgroundTasks, HTTPException, Query, Request, status

from backend.app.schemas import JobResponse
from backend.app.services.pipeline import run_job

router = APIRouter(prefix="/api", tags=["jobs"])


@router.post("/refresh", response_model=JobResponse, status_code=status.HTTP_202_ACCEPTED)
def refresh(request: Request, background_tasks: BackgroundTasks):
    storage = request.app.state.storage
    job = storage.create_job(list(request.app.state.settings.active_sources))
    background_tasks.add_task(run_job, job.id, storage)
    return job


@router.get("/jobs", response_model=list[JobResponse])
def list_jobs(request: Request, limit: int = Query(50, ge=1, le=200),
              offset: int = Query(0, ge=0)):
    return request.app.state.storage.list_jobs(limit=limit, offset=offset)


@router.get("/jobs/{job_id}", response_model=JobResponse)
def get_job(job_id: str, request: Request):
    job = request.app.state.storage.get_job(job_id)
    if job is None:
        raise HTTPException(404, "Job not found")
    return job
