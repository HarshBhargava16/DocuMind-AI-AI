
import httpx
from urllib.parse import urlparse

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, HttpUrl
from starlette.concurrency import run_in_threadpool

from app.services.document_services import extract_pdf_text

router = APIRouter()


class DocumentRequest(BaseModel):
    document_id: str
    workspace_id: str
    file_url: HttpUrl


@router.get("/test")
def test_document():
    return {
        "message": "Document routes working"
    }


@router.post("/process")
async def process_document(request: DocumentRequest):

    file_url = str(request.file_url)

    # Validate Cloudinary hostname
    hostname = urlparse(file_url).hostname

    if hostname != "res.cloudinary.com":
        raise HTTPException(
            status_code=400,
            detail="Invalid Cloudinary URL"
        )

    try:
        # Download PDF from Cloudinary
        async with httpx.AsyncClient(
            timeout=60.0,
            follow_redirects=False
        ) as client:

            async with client.stream("GET", file_url) as response:

                response.raise_for_status()

                file_bytes = bytearray()

                # Limit download size to 20 MB
                async for chunk in response.aiter_bytes():
                    file_bytes.extend(chunk)

                    if len(file_bytes) > 20 * 1024 * 1024:
                        raise HTTPException(
                            status_code=413,
                            detail="PDF size exceeds 20 MB limit"
                        )

        # Validate actual PDF content
        if not file_bytes.startswith(b"%PDF-"):
            raise HTTPException(
                status_code=400,
                detail="Invalid PDF file"
            )

        # Extract PDF text
        result = await run_in_threadpool(
            extract_pdf_text,
            bytes(file_bytes)
        )

        return {
            "message": "Document processed successfully",
            "document_id": request.document_id,
            "workspace_id": request.workspace_id,
            "total_pages": result["total_pages"],
            "extracted_text": result["extracted_text"]
        }

    except HTTPException:
        raise

    except httpx.HTTPStatusError:
        raise HTTPException(
            status_code=400,
            detail="Unable to download PDF from Cloudinary"
        )

    except httpx.RequestError:
        raise HTTPException(
            status_code=502,
            detail="Cloudinary download request failed"
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Document processing failed: {str(error)}"
        )
    