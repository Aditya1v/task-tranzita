from rag.vectorstore import vector_store

retriever = vector_store.as_retriever(
  search_type = "similarity"
)

def retrieve_documents(question: str):
  return retriever.invoke(question)