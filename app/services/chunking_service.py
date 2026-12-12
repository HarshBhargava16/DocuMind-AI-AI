from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.services.document_services import extract_pdf_text


def getChunksOfDocument(file_bytes, document_id, workspace_id):

    result = extract_pdf_text(file_bytes)

    total_pages = result["total_pages"]
    documents = result["documents"]

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )

    chunks = splitter.split_documents(documents)

    for chunk in chunks:
        chunk.metadata["document_id"] = document_id
        chunk.metadata["workspace_id"] = workspace_id

    return {
        "total_pages": total_pages,
        "total_chunks": len(chunks),
        "chunks": chunks
    }