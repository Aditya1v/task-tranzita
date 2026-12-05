# Task Tranzita RAG API

Task Tranzita is a FastAPI-based Retrieval-Augmented Generation (RAG) service for uploading documents, searching their content, and answering questions using an LLM.

Uploaded PDF, DOCX, and TXT files are processed asynchronously by a background worker. The extracted text is split into chunks, converted into embeddings, and stored in ChromaDB. Chat queries retrieve relevant document chunks and use Groq through LangChain to generate responses.

## Features

- Chat over uploaded documents
- PDF, DOCX, and TXT document support
- Asynchronous document processing queue
- Chunking and embedding generation
- Persistent vector storage with ChromaDB
- Document listing and deletion
- Processing job status and queue monitoring
- Interactive API documentation with Swagger UI

## Tech Stack

- **API:** FastAPI, Uvicorn
- **LLM:** Groq through LangChain
- **Embeddings:** Hugging Face `sentence-transformers/all-MiniLM-L6-v2`
- **Vector database:** ChromaDB
- **Document loading:** PyPDF, Docx2txt, and text loaders
- **Queue:** Python `Queue` with a background worker thread

## Project Structure

```text
.
├── main.py                  # FastAPI application setup
├── routes/
│   ├── chat.py              # Chat endpoint
│   └── documents.py         # Upload, document, job, and queue endpoints
├── services/
│   ├── chat_services.py     # RAG chat workflow
│   └── document_services.py # Upload and document processing workflow
├── rag/
│   ├── chunking.py          # Text splitting configuration
│   ├── embedding.py         # Embedding model configuration
│   ├── loader.py            # Document loaders
│   ├── llm.py               # Groq model configuration
│   ├── prompt.py            # Chat prompt template
│   ├── reterival.py         # Vector similarity retrieval
│   └── vectorstore.py       # ChromaDB configuration
├── Jobs/
│   ├── jobs.py              # In-memory job tracking
│   └── queue_manager.py     # FIFO worker queue
├── model/
│   └── schema.py            # Pydantic request models
├── postman/
│   └── API End-Points.postman_collection.json
├── project_db/              # Persistent ChromaDB data
├── uploads/                 # Temporary uploaded files
├── response.json            # Example API response collection
└── requirements.txt
```

## Requirements

- Python 3.10 or newer
- A Groq API key
- Internet access on the first run to download the embedding model

## Installation

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the Python dependencies:

```bash
python3 -m pip install -r requirements.txt
```

The document loaders and vector database require a few supporting packages. If they are not already available, install:

```bash
python3 -m pip install chromadb pypdf docx2txt python-multipart
```

Create a `.env` file in the project root:

```dotenv
GROQ_API_KEY=your_groq_api_key
```

## Running the API

Start the development server:

```bash
python3 -m uvicorn main:app --reload
```

The API is available at:

- Base URL: `http://127.0.0.1:8000`
- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## API Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/api/check` | Health check |
| `POST` | `/api/chat` | Ask a question against uploaded documents |
| `POST` | `/api/upload` | Upload and queue a document |
| `GET` | `/api/documents` | List processed documents |
| `DELETE` | `/api/documents/{document_id}` | Delete a document and its vectors |
| `GET` | `/api/jobs/{job_id}` | Check document processing status |
| `GET` | `/api/queue` | Check queue capacity and worker status |

### Health Check

```bash
curl http://127.0.0.1:8000/api/check
```

### Upload a Document

```bash
curl -X POST \
  -F "file=@/path/to/document.pdf" \
  http://127.0.0.1:8000/api/upload
```

Example response:

```json
{
  "message": "Document added to processing queue",
  "job_id": "827705d8-a034-45ef-8b9c-6cce8f5c63ab",
  "document_id": "d13037d4-e391-436f-a1ce-a6641b196d2e",
  "status": "QUEUED",
  "jobs_waiting": 0
}
```

### Check Processing Status

```bash
curl http://127.0.0.1:8000/api/jobs/827705d8-a034-45ef-8b9c-6cce8f5c63ab
```

### List Documents

```bash
curl http://127.0.0.1:8000/api/documents
```

### Chat with Documents

```bash
curl -X POST \
  -H "Content-Type: application/json" \
  -d '{"question":"What is this document about?"}' \
  http://127.0.0.1:8000/api/chat
```

Example response:

```json
{
  "question": "What is this document about?",
  "answer": "The answer is generated from the relevant document context."
}
```

### Delete a Document

```bash
curl -X DELETE \
  http://127.0.0.1:8000/api/documents/d13037d4-e391-436f-a1ce-a6641b196d2e
```

## Processing Flow

1. The client uploads a PDF, DOCX, or TXT file.
2. The API saves it temporarily and creates a unique document ID and job ID.
3. The file is added to a FIFO queue with a maximum capacity of 100 jobs.
4. The background worker loads the document and splits it into chunks.
5. Hugging Face embeddings are generated and stored in ChromaDB.
6. Chat queries retrieve similar chunks and send them as context to Groq.
7. Job status is available while processing and after completion or failure.

## Postman Collection

The Postman collection is available at:

```text
postman/API End-Points.postman_collection.json
```

Import it into Postman to test the available endpoints.

## Important Notes

- Job data is stored in memory and is reset when the server restarts.
- The queue is single-process and is not designed for distributed workers.
- Uploaded files are removed after processing or when an upload fails.
- ChromaDB data persists under `project_db/`.
- The chat prompt can answer normal conversation questions, but document questions use only retrieved context.
