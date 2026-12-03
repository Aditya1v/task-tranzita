from rag.reterival import retrieve_documents
from rag.prompt import prompt
from rag.llm import llm

def chat_with_documents(question: str) -> dict:

  docs = retrieve_documents(question)

  context = "\n\n".join(doc.page_content for doc in docs)

  final_prompt = prompt.invoke({
    "context": context,
    "question": question
  })

  response = llm.invoke(final_prompt)

  return{
    "question":question,
    "answer":response.content
  }

