
from fastapi import (
    APIRouter,
    File,
    HTTPException,
    UploadFile,
    BackgroundTasks
)

from Jobs.jobs import create_job, get_job

from services.document_services import (
    save_uploaded_file,
    process_document,
    list_documents,
    remove_document
)


router = APIRouter()


# Upload document nd create job
@router.post("/upload")
async def upload_file(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...)
):
    try:

        # Save uploaded document
        uploaded = await save_uploaded_file(file)

        # Create unique job
        job_id = create_job(uploaded["filename"])

        # Schedule background processing
        background_tasks.add_task(
            process_document,
            job_id,
            uploaded["file_path"],
            uploaded["filename"],
            uploaded["document_id"]
        )

        return {
            "message": "Document uploaded successfully",
            "job_id": job_id,
            "document_id": uploaded["document_id"],
            "status": "PENDING"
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


# Get all documents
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

