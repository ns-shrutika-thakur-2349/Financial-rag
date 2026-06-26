from fastapi import (
    FastAPI,
    Request
)
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import (
    CORSMiddleware
)
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
from pathlib import Path

from app.core.config import settings
from app.core.logger import logger

from app.api.routes import router as rag_router
from app.api.health import router as health_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for FastAPI."""
    logger.info("Application starting...")
    yield
    logger.info("Application shutting down...")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Financial RAG System for querying 10-K documents",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(
    request: Request,
    exc: Exception
):
    logger.error(
        f"Unhandled exception: {str(exc)}"
    )
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal Server Error",
            "detail": str(exc)
        }
    )


app.include_router(
    health_router
)

app.include_router(
    rag_router
)


@app.get("/")
def root():
    """Root endpoint with API info."""
    return {
        "application": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "status": "running"
    }


# # Mount frontend static files (if built)
# frontend_build_path = Path(__file__).parent / "frontend_build"
# if frontend_build_path.exists():
#     app.mount(
#         "/",
#         StaticFiles(
#             directory=str(frontend_build_path),
#             html=True
#         ),
#         name="frontend"
#     )
#     logger.info("Frontend static files mounted successfully")
# else:
#     logger.warning(
#         "Frontend build directory not found. "
#         "Run 'npm run build' in frontend/ directory"
#     )