from fastapi import FastAPI
from contextlib import asynccontextmanager
from routes.chat import router as chat_router
from routes.documents import router as documents_router
from Jobs.queue_manager import start_worker, stop_worker

# lifespan ke liye hai 
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Start background worker
    start_worker()
    print("RAG Queue Worker Started")
    yield
    # Stop worker during shutdown
    stop_worker()
    print("RAG Queue Worker Stopped")

app = FastAPI(title="EndPoint" , lifespan=lifespan)

app.include_router(chat_router, prefix="/api", tags=["Chat"])
app.include_router(documents_router, prefix="/api", tags=["Documents"])


@app.get("/api/check")
def home():
    return {"message": "RAG Pipeline API is running successfully."}
