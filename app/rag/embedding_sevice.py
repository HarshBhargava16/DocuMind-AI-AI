from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma


def generate_embeddings(chunks, document_id):

    embedding = OpenAIEmbeddings(
        model="text-embedding-3-small"
    )

    ids = [
        f"{document_id}_{chunk.metadata['chunk_index']}"
        for chunk in chunks
    ]

    vectorDB = Chroma.from_documents(
        documents=chunks,
        embedding=embedding,
        ids=ids,
        persist_directory="./db",
        collection_name="documind_documents"
    )

    return vectorDB