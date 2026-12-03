from fastapi import FastAPI

from routes.chat import router as chat_router
from routes.documents import router as documents_router


app = FastAPI(title="EndPoint")

app.include_router(chat_router, prefix="/api", tags=["Chat"])
app.include_router(documents_router, prefix="/api", tags=["Documents"])


@app.get("/api/check")
def home():
    return {"message": "RAG Pipeline API is running successfully."}
