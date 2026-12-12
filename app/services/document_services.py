import os
import tempfile

from langchain_community.document_loaders import PyPDFLoader


def extract_pdf_text(file_bytes):

    temp_file_path = None

    try:
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".pdf"
        ) as temp_file:

            temp_file.write(file_bytes)
            temp_file_path = temp_file.name

        loader = PyPDFLoader(temp_file_path)

        documents = loader.load()

        return {
            "total_pages": len(documents),
            "documents": documents
        }

    finally:
        if temp_file_path and os.path.exists(temp_file_path):
            os.remove(temp_file_path)