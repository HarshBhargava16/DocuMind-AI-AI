from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma


def get_vector_store():

    embedding = OpenAIEmbeddings(
        model="text-embedding-3-small"
    )

    vectorDB = Chroma(
        collection_name="documind_documents",
        embedding_function=embedding,
        persist_directory="./db"
    )

    return vectorDB