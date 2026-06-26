from fastapi import APIRouter

from app.api.schemas import HealthResponse
from app.services.rag_service import RAGService

router = APIRouter(
    prefix="/health",
    tags=["Health"]
)

rag_service = RAGService()


@router.get(
    "/",
    response_model=HealthResponse
)
def health_check():

    stats = rag_service.get_stats()

    return HealthResponse(
        status="healthy",
        total_documents=stats[
            "total_documents"
        ],
        total_chunks=stats[
            "total_chunks"
        ]
    )