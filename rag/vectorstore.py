from langchain_community.vectorstores import Chroma

from rag.embedding import embedding

vector_store = Chroma(
  persist_directory="project_db",
  embedding_function=embedding,
)