from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

import uuid

from dotenv import load_dotenv
from fastapi import FastAPI ,UploadFile ,File
from pydantic import BaseModel

from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.prompts import ChatPromptTemplate
import os

load_dotenv()

app = FastAPI(title="EndPoint")


embeddings = HuggingFaceEmbeddings(
  model_name="sentence-transformers/all-MiniLM-L6-v2"
)

vector_store = Chroma(
  persist_directory="project_db",
  embedding_function=embeddings
)

retriever = vector_store.as_retriever(
  search_type="similarity"
)

llm = ChatGroq(
  model="openai/gpt-oss-120b",
  temperature=0.5
)

prompt = ChatPromptTemplate.from_messages([
  ("system",
  """
  ROLE:
  You are a helpful AI assistant that can handle normal conversations
  as well as answer questions about the user's documents.

  TASK:
  Understand the user's query and respond appropriately.
  If the query is related to the provided document, answer using the context.
  If the query is a normal conversation, respond naturally.

  RULES:
  - For document-related questions, use only the provided context.
  - Do not make up information about the document.
  - If the answer is not present in the context, say:
    "I could not find the answer in the document."
  - For greetings, casual conversations, and general interactions,
    respond normally without requiring document context.
  - Do not force every conversation to be related to the document.

  TONE:
  - Be friendly, helpful, and professional.
  - Use simple and clear language.
  - Keep answers concise but informative.

  INFORMATION:
  Context contains relevant information retrieved from the user's document.
  It should only be used when the user's question is document-related.
  """),
  ("human",
  """
  Context: {context}
  Question: {question}
  """)
])


class ChatRequest(BaseModel):
  question: str


@app.get("/hello")
def home():
  return {"message": "RAG API is running"}


@app.post("/api/chat")
def chat(request: ChatRequest):

  docs = retriever.invoke(request.question)

  context = "\n\n".join(
    doc.page_content for doc in docs
  )

  final_prompt = prompt.invoke({
    "context": context,
    "question": request.question
  })

  response = llm.invoke(final_prompt)

  return {
    "question": request.question,
    "answer": response.content
  }


@app.post("/api/upload")
async def upload_file(file: UploadFile = File(...)):

  document_id = str(uuid.uuid4())

  file_path = f"temp_{document_id}.pdf"

  try:
    with open(file_path, "wb") as f:
      f.write(await file.read())
    
    loader = PyPDFLoader(file_path)
    documents = loader.load()
    print("Pages loaded:", len(documents))
    print(documents[0])

    splitter = RecursiveCharacterTextSplitter(
      chunk_size = 1000,
      chunk_overlap = 200
    )
    
    chunks = splitter.split_documents(documents)
    print("Chunks created:", len(chunks))

    for chunk in chunks:
      chunk.metadata["document_id"] = document_id
      chunk.metadata["filename"] = file.filename
    
    vector_store.add_documents(chunks)
  
    os.remove(file_path) # tempory delete
  
    return {
      "message": "PDF uploaded successfully",
      "document_id": document_id,
      "filename": file.filename,
      "pages": len(documents),
      "chunks": len(chunks)
    }

  finally:
    if os.path.exists(file_path):
      os.remove(file_path)


@app.get("/api/documents")
def get_documents():

  data = vector_store.get(include=["metadatas"])
  documents = {}

  for metadata in data["metadatas"]:

    document_id = metadata.get("document_id")
    filename = metadata.get("filename")

    if document_id not in documents:
      documents[document_id] = {
        "document_id": document_id,
        "filename": filename,
        "chunks": 0
      }

    documents[document_id]["chunks"] += 1

    return {
      "total_documents": len(documents),
      "documents": list(documents.values())
    }


@app.delete("/api/documents/{document_id}")
def delete_document(document_id: str):

  data = vector_store.get(include=["metadatas"])
  document_found = False

  for metadata in data["metadatas"]:
    if metadata.get("document_id") == document_id:
      document_found = True
      break

  if not document_found:
    return {
      "message": f"No document found with ID: {document_id}"
    }

  vector_store.delete(filter={"document_id": document_id})

  return {
    "message": f"Document with ID: {document_id} deleted successfully"
  }

