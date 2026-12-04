
from fastapi import (
    APIRouter,
    File,
    HTTPException,
    UploadFile
)

from queue import Full

from Jobs.jobs import create_job, get_job, update_job

from Jobs.queue_manager import (
    enqueue_job,
    get_queue_status
)

from services.document_services import (
    save_uploaded_file,
    list_documents,
    remove_document
)

import os


router = APIRouter()


# Upload document and enqueue job
@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):

    try:

        # Save document
        uploaded = await save_uploaded_file(file)

        # Create Job ID
        job_id = create_job(uploaded["filename"])

        try:
            # Add job to FIFO queue
            queue_position = enqueue_job(
                job_id,
                uploaded["file_path"],
                uploaded["filename"],
                uploaded["document_id"]
            )

        except Full:

            update_job(
                job_id,
                "FAILED",
                0,
                "Queue is full. Try again later."
            )

            if os.path.exists(uploaded["file_path"]):
                os.remove(uploaded["file_path"])

            raise HTTPException(
                status_code=503,
                detail="Job queue is full"
            )

        return {
            "message": "Document added to processing queue",
            "job_id": job_id,
            "document_id": uploaded["document_id"],
            "status": "QUEUED",
            "jobs_waiting": queue_position
        }

    except ValueError as exc:

        raise HTTPException(
            status_code=400,
            detail=str(exc)
        )


# Check job status
@router.get("/jobs/{job_id}")
def check_job_status(job_id: str):

    job = get_job(job_id)

    if job is None:

        raise HTTPException(
            status_code=404,
            detail="Job not found"
        )

    return job


# Check queue status
@router.get("/queue")
def check_queue():

    return get_queue_status()


# Get documents
@router.get("/documents")
def get_documents():

    return list_documents()


# Delete document
@router.delete("/documents/{document_id}")
def delete_document(document_id: str):

    result = remove_document(document_id)

    if not result["found"]:

        raise HTTPException(
            status_code=404,
            detail=result["message"]
        )

    return {
        "message": result["message"]
    }
