from fastapi import FastAPI

from app.routes.document_routes import router as document_router

app = FastAPI(
    title="DocuMind AI",
    description="AI Document Processing Service",
    version="1.0.0"
)

app.include_router(
    document_router,
    prefix="/api/v1/documents",
    tags=["Documents"]
)


@app.get("/")
def get_check():
    return {
        "message": "DocuMind AI service running"
    }