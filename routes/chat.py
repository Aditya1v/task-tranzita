from fastapi import APIRouter
from services.chat_services import chat_with_documents
from model.schema import ChatRequest
router = APIRouter()

@router.post("/chat")
def chat(request:ChatRequest):
  return chat_with_documents(request.question)