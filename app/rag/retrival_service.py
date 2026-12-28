from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from app.rag.vector_store_service import get_vector_store


llm = ChatOpenAI(model="gpt-4o-mini")


def formatte_doc(docs):
    formatted = []
    for doc in docs:
        meta = doc.metadata or {}
        doc_id = meta.get("document_id", "unknown")
        page = meta.get("page", "unknown")
        chunk_index = meta.get("chunk_index", "unknown")
        formatted.append(
    f"- [doc: {doc_id} | page: {page} | chunk: {chunk_index}]\n"
    f"{doc.page_content}"
)
        
    return "\n\n".join(formatted)

def get_sources(docs):

    sources = []

    for doc in docs:
        meta = doc.metadata or {}

        source = {
            "document_id": meta.get("document_id"),
            "page": meta.get("page"),
            "chunk_index": meta.get("chunk_index")
        }

        sources.append(source)

    return sources

def retrival_service(user_question, workspace_id):

    vectorDB = get_vector_store()

    retriever = vectorDB.as_retriever(
        search_type="similarity",
        search_kwargs={
            "k": 4,
            "filter": {
                "workspace_id": str(workspace_id)
            }
        }
    )

    retriever_docs = retriever.invoke(user_question)

    context = formatte_doc(retriever_docs)

    sources = get_sources(retriever_docs)

    
    prompt = ChatPromptTemplate.from_template("""
    Answer the question using only the context below.

    If the answer is not available in the context,
    say that you don't have enough information.

    Context:
    {context}

    Question:
    {user_question}
    """)

    final_prompt = prompt.format(
        context=context,
        user_question=user_question
    )

    response = llm.invoke(final_prompt)

    return {
    "answer": response.content,
    "sources": sources
}