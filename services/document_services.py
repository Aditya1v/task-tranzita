import os
import tempfile
import uuid

from pathlib import Path
from fastapi import UploadFile

from Jobs.jobs import update_job

from rag.loader import load_documents
from rag.chunking import split_documents
from rag.vectorstore import vector_store


# upload karne ke liye
UPLOAD_DIR = "uploads"

os.makedirs(UPLOAD_DIR, exist_ok=True)


async def save_uploaded_file(file: UploadFile):

  filename = file.filename or "uploaded_file"

  extension = Path(filename).suffix.lower()

  if extension not in {".pdf", ".docx", ".txt"}:
    raise ValueError("Unsupported file format")

  content = await file.read()

  if not content:
    raise ValueError("Uploaded file is empty")

  document_id = str(uuid.uuid4())

  file_path = os.path.join(
    UPLOAD_DIR,
    f"{document_id}{extension}"
  )

  with open(file_path, "wb") as f:
    f.write(content)

  return {
    "file_path": file_path,
    "filename": filename,
    "document_id": document_id
  }



def process_document(job_id, file_path, filename, document_id):
  try:
    # Extract text
    update_job(
      job_id,
      "PROCESSING",
      10,
      "Extracting text from document",
      
    )

    documents = load_documents(file_path)

    if not documents:
      raise ValueError("No readable content found")

    # Create chunks
    update_job(
      job_id,
      "PROCESSING",
      30,
      "Splitting document into chunks"
    )

    chunks = split_documents(documents)

    if not chunks:
      raise ValueError("No text chunks generated")

    # Add metadata
    for chunk in chunks:
      chunk.metadata["document_id"] = document_id
      chunk.metadata["job_id"] = job_id
      chunk.metadata["filename"] = filename

    # Generate embeddings and store
    update_job(
      job_id,
      "PROCESSING",
      50,
      "Generating embeddings and storing in ChromaDB"
    )

    vector_store.add_documents(chunks)

    # Complete job
    update_job(
      job_id,
      "COMPLETED",
      100,
      "Document successfully processed"
    )

  except Exception as e:
    update_job(
      job_id,
      "FAILED",
      0,
      str(e)
    )

  finally:
    if os.path.exists(file_path):
      os.remove(file_path)


# get all documents ke liye 
def list_documents() -> dict:
    data = vector_store.get(include=["metadatas"])
    documents = {}

    for metadata in data.get("metadatas") or []:
      if not metadata:
        continue

      document_id = metadata.get("document_id")
      if not document_id:
        continue

      if document_id not in documents:
        documents[document_id] = {
          "document_id": document_id,
          "filename": metadata.get("filename"),
          "job_id": metadata.get("job_id"),
          "chunks": 0,
        }

      documents[document_id]["chunks"] += 1

    return {
      "total_documents": len(documents),
      "documents": list(documents.values()),
    }

# delete karne ke liye 
def remove_document(document_id: str) -> dict:
  data = vector_store.get(
    where={"document_id": document_id},
    include=["metadatas"],
  )

  if not data.get("ids"):
    return {
      "found": False,
      "message": f"No document found with ID: {document_id}",
    }

  vector_store.delete(where={"document_id": document_id})

  return {
    "found": True,
    "message": f"Document with ID: {document_id} deleted successfully",
  }