# from fastapi import (
#     APIRouter,
#     HTTPException,
#     status,
#     UploadFile,
#     File
# )
# import os
# import shutil
# from pathlib import Path

# from app.api.schemas import (
#     QueryRequest,
#     QueryResponse,
#     IngestRequest,
#     IngestResponse,
#     UploadResponse,
#     TriggerIngestionRequest,
#     ListDocumentsResponse,
#     ContextRequest,
#     ContextResponse,
#     ErrorResponse
# )

# from app.services.rag_service import (
#     RAGService
# )

# from app.ingestion.ingest_pipeline import (
#     IngestionPipeline
# )

# from app.core.logger import logger

# router = APIRouter(
#     prefix="/rag",
#     tags=["Financial RAG"]
# )

# rag_service = RAGService()
# ingestion_pipeline = IngestionPipeline()


# # ============================================
# # STEP 0: UPLOAD DOCUMENTS
# # ============================================
# @router.post(
#     "/upload",
#     response_model=UploadResponse,
#     responses={
#         200: {"description": "File uploaded successfully"},
#         400: {"model": ErrorResponse},
#         500: {"model": ErrorResponse}
#     }
# )
# def upload_document(
#     file: UploadFile = File(...)
# ):
#     """
#     Step 0: Upload a PDF document for later ingestion.
    
#     Files are saved to 'data/raw/' directory.
#     Next step: Use /ingest-trigger to process the uploaded file.
#     """
#     try:
#         # Create upload directory if it doesn't exist
#         upload_dir = Path("data/raw")
#         upload_dir.mkdir(parents=True, exist_ok=True)

#         file_path = upload_dir / file.filename

#         # Save file
#         with open(file_path, "wb") as buffer:
#             shutil.copyfileobj(file.file, buffer)

#         logger.info(
#             f"File uploaded: {file.filename} "
#             f"at {file_path}"
#         )

#         return UploadResponse(
#             status="success",
#             message="File uploaded successfully",
#             filename=file.filename,
#             file_path=str(file_path)
#         )

#     except Exception as e:
#         logger.error(
#             f"Upload error: {str(e)}"
#         )
#         raise HTTPException(
#             status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
#             detail=str(e)
#         )


# # ============================================
# # STEP 1: INGEST DOCUMENT (Direct Path)
# # ============================================
# @router.post(
#     "/ingest",
#     response_model=IngestResponse,
#     responses={
#         200: {"description": "Ingestion successful"},
#         400: {"model": ErrorResponse},
#         500: {"model": ErrorResponse}
#     }
# )
# def ingest_document(
#     request: IngestRequest
# ):
#     """
#     Step 1 (Alternative): Ingest and process a document directly.
    
#     Use this when you have the file already in the system.
#     Provide the full file path to the PDF.
    
#     Alternative workflow: /upload → /ingest-trigger
#     """
#     try:
#         logger.info(
#             f"Ingesting {request.file_path} "
#             f"for {request.company}"
#         )

#         ingestion_pipeline.ingest_pdf(
#             pdf_path=request.file_path,
#             company=request.company,
#             document_type=request.document_type
#         )

#         chunks_count = (
#             rag_service.store.count()
#         )

#         return IngestResponse(
#             status="success",
#             message=(
#                 f"Document processed "
#                 f"successfully"
#             ),
#             chunks_created=chunks_count
#         )

#     except FileNotFoundError as e:
#         logger.error(
#             f"File not found: {str(e)}"
#         )
#         raise HTTPException(
#             status_code=status.HTTP_400_BAD_REQUEST,
#             detail=f"File not found: {request.file_path}"
#         )

#     except Exception as e:
#         logger.error(
#             f"Ingestion error: {str(e)}"
#         )
#         raise HTTPException(
#             status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
#             detail=str(e)
#         )


# # ============================================
# # STEP 2: TRIGGER INGESTION (After Upload)
# # ============================================
# @router.post(
#     "/ingest-trigger",
#     response_model=IngestResponse,
#     responses={
#         200: {"description": "Ingestion triggered"},
#         400: {"model": ErrorResponse},
#         500: {"model": ErrorResponse}
#     }
# )
# def trigger_ingestion(
#     request: TriggerIngestionRequest
# ):
#     """
#     Step 2: Trigger ingestion for a previously uploaded document.
    
#     Prerequisite: File must exist in data/raw/ directory.
    
#     Workflow:
#     1. /upload (upload the file)
#     2. /ingest-trigger (process it)
#     3. /documents (verify ingestion)
#     """
#     try:
#         file_path = Path("data/raw") / request.filename

#         if not file_path.exists():
#             raise FileNotFoundError(
#                 f"File not found: {request.filename}"
#             )

#         logger.info(
#             f"Triggering ingestion for "
#             f"{request.filename}"
#         )

#         ingestion_pipeline.ingest_pdf(
#             pdf_path=str(file_path),
#             company=request.company,
#             document_type=request.document_type
#         )

#         chunks_count = (
#             rag_service.store.count()
#         )

#         return IngestResponse(
#             status="success",
#             message=(
#                 f"Document processed "
#                 f"successfully"
#             ),
#             chunks_created=chunks_count
#         )

#     except FileNotFoundError as e:
#         logger.error(
#             f"File not found: {str(e)}"
#         )
#         raise HTTPException(
#             status_code=status.HTTP_400_BAD_REQUEST,
#             detail=str(e)
#         )

#     except Exception as e:
#         logger.error(
#             f"Ingestion trigger error: {str(e)}"
#         )
#         raise HTTPException(
#             status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
#             detail=str(e)
#         )


# # ============================================
# # STEP 3: LIST ALL DOCUMENTS
# # ============================================
# @router.get(
#     "/documents",
#     response_model=ListDocumentsResponse,
#     responses={
#         200: {"description": "Documents list"},
#         500: {"model": ErrorResponse}
#     }
# )
# def list_documents():
#     """
#     Step 3: Retrieve all ingested documents with their metadata.
    
#     Use this to:
#     - Verify documents were ingested successfully
#     - Track document metadata (company, type, chunk count)
#     - Monitor ingestion history
    
#     Next step: Use /context or /query to search documents.
#     """
#     try:
#         result = rag_service.list_all_documents()
#         return result

#     except Exception as e:
#         logger.error(
#             f"List documents error: {str(e)}"
#         )
#         raise HTTPException(
#             status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
#             detail=str(e)
#         )


# # ============================================
# # STEP 4: RETRIEVE CONTEXT ONLY
# # ============================================
# @router.post(
#     "/context",
#     response_model=ContextResponse,
#     responses={
#         200: {"description": "Context retrieved"},
#         400: {"model": ErrorResponse},
#         500: {"model": ErrorResponse}
#     }
# )
# def retrieve_context(
#     request: ContextRequest
# ):
#     """
#     Step 4: Retrieve context documents without generating an answer.
    
#     Use this to:
#     - Get raw document chunks matching the question
#     - Inspect what the RAG system retrieves
#     - Process context with external LLM
#     - Verify document relevance
    
#     Parameters:
#     - question: Your query
#     - top_k: Number of context chunks (default: 5)
    
#     Next step: Review context, then use /query for full answer.
#     """
#     try:
#         result = rag_service.get_context_only(
#             question=request.question,
#             top_k=request.top_k
#         )
#         return result

#     except Exception as e:
#         logger.error(
#             f"Context retrieval error: {str(e)}"
#         )
#         raise HTTPException(
#             status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
#             detail=str(e)
#         )


# # ============================================
# # STEP 5: FULL RAG QUERY WITH ANSWER
# # ============================================
# @router.post(
#     "/query",
#     response_model=QueryResponse,
#     responses={
#         200: {"description": "Query result"},
#         400: {"model": ErrorResponse},
#         500: {"model": ErrorResponse}
#     }
# )
# def query_rag(
#     request: QueryRequest
# ):
#     """
#     Step 5: Query financial documents using full RAG pipeline.
    
#     This endpoint:
#     - Searches the vector database for relevant documents
#     - Retrieves context based on similarity
#     - Returns the context as the answer
    
#     Parameters:
#     - question: Your financial question
#     - top_k: Number of context chunks (default: 5)
    
#     Complete Workflow:
#     1. /upload → Upload PDF files
#     2. /ingest-trigger → Process uploaded files
#     3. /documents → Verify ingestion
#     4. /context → Inspect retrieved documents
#     5. /query → Get full answer (THIS STEP)
#     """
#     try:
#         result = rag_service.query(
#             question=request.question,
#             top_k=request.top_k
#         )
#         return result

#     except Exception as e:
#         logger.error(
#             f"Query error: {str(e)}"
#         )
#         raise HTTPException(
#             status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
#             detail=str(e)
#         )

from fastapi import (
    APIRouter,
    HTTPException,
    status,
    UploadFile,
    File
)
import os
import shutil
from pathlib import Path

from app.api.schemas import (
    QueryRequest,
    QueryResponse,
    IngestRequest,
    IngestResponse,
    UploadResponse,
    TriggerIngestionRequest,
    ListDocumentsResponse,
    ContextRequest,
    ContextResponse,
    ErrorResponse
)

from app.services.rag_service import (
    RAGService
)

from app.ingestion.ingest_pipeline import (
    IngestionPipeline
)

from app.core.logger import logger

router = APIRouter(
    prefix="/rag",
    tags=["Financial RAG"]
)

rag_service = RAGService()
ingestion_pipeline = IngestionPipeline()


# ============================================
# STEP 0: UPLOAD DOCUMENTS
# ============================================
@router.post(
    "/upload",
    response_model=UploadResponse,
    responses={
        200: {"description": "File uploaded successfully"},
        400: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
def upload_document(
    file: UploadFile = File(...)
):
    """
    Step 0: Upload a PDF document for later ingestion.
    
    Files are saved to 'data/raw/' directory.
    Next step: Use /ingest-trigger to process the uploaded file.
    """
    try:
        # Create upload directory if it doesn't exist
        upload_dir = Path("data/raw")
        upload_dir.mkdir(parents=True, exist_ok=True)

        file_path = upload_dir / file.filename

        # Save file
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        logger.info(
            f"File uploaded: {file.filename} "
            f"at {file_path}"
        )

        return UploadResponse(
            status="success",
            message="File uploaded successfully",
            filename=file.filename,
            file_path=str(file_path)
        )

    except Exception as e:
        logger.error(
            f"Upload error: {str(e)}"
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


# ============================================
# STEP 1: INGEST DOCUMENT (Direct Path)
# ============================================
@router.post(
    "/ingest",
    response_model=IngestResponse,
    responses={
        200: {"description": "Ingestion successful"},
        400: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
def ingest_document(
    request: IngestRequest
):
    """
    Step 1 (Alternative): Ingest and process a document directly.
    
    Use this when you have the file already in the system.
    Provide the full file path to the PDF.
    
    Alternative workflow: /upload → /ingest-trigger
    """
    try:
        logger.info(
            f"Ingesting {request.file_path} "
            f"for {request.company}"
        )

        ingestion_pipeline.ingest_pdf(
            pdf_path=request.file_path,
            company=request.company,
            document_type=request.document_type
        )

        chunks_count = (
            rag_service.store.count()
        )

        return IngestResponse(
            status="success",
            message=(
                f"Document processed "
                f"successfully"
            ),
            chunks_created=chunks_count
        )

    except FileNotFoundError as e:
        logger.error(
            f"File not found: {str(e)}"
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File not found: {request.file_path}"
        )

    except Exception as e:
        logger.error(
            f"Ingestion error: {str(e)}"
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


# ============================================
# STEP 2: TRIGGER INGESTION (After Upload)
# ============================================
@router.post(
    "/ingest-trigger",
    response_model=IngestResponse,
    responses={
        200: {"description": "Ingestion triggered"},
        400: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
def trigger_ingestion(
    request: TriggerIngestionRequest
):
    """
    Step 2: Trigger ingestion for a previously uploaded document.
    
    Prerequisite: File must exist in data/raw/ directory.
    
    Workflow:
    1. /upload (upload the file)
    2. /ingest-trigger (process it)
    3. /documents (verify ingestion)
    """
    try:
        file_path = Path("data/raw") / request.filename

        if not file_path.exists():
            raise FileNotFoundError(
                f"File not found: {request.filename}"
            )

        logger.info(
            f"Triggering ingestion for "
            f"{request.filename}"
        )

        ingestion_pipeline.ingest_pdf(
            pdf_path=str(file_path),
            company=request.company,
            document_type=request.document_type
        )

        chunks_count = (
            rag_service.store.count()
        )

        return IngestResponse(
            status="success",
            message=(
                f"Document processed "
                f"successfully"
            ),
            chunks_created=chunks_count
        )

    except FileNotFoundError as e:
        logger.error(
            f"File not found: {str(e)}"
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

    except Exception as e:
        logger.error(
            f"Ingestion trigger error: {str(e)}"
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


# ============================================
# STEP 3: LIST ALL DOCUMENTS
# ============================================
@router.get(
    "/documents",
    response_model=ListDocumentsResponse,
    responses={
        200: {"description": "Documents list"},
        500: {"model": ErrorResponse}
    }
)
def list_documents():
    """
    Step 3: Retrieve all ingested documents with their metadata.
    
    Use this to:
    - Verify documents were ingested successfully
    - Track document metadata (company, type, chunk count)
    - Monitor ingestion history
    
    Next step: Use /context or /query to search documents.
    """
    try:
        result = rag_service.list_all_documents()
        return result

    except Exception as e:
        logger.error(
            f"List documents error: {str(e)}"
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


# ============================================
# STEP 4: RETRIEVE CONTEXT ONLY (Simple)
# ============================================
@router.post(
    "/context",
    response_model=ContextResponse,
    responses={
        200: {"description": "Context retrieved"},
        400: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
def retrieve_context(
    request: ContextRequest
):
    """
    Step 4: Retrieve context documents without generating an answer.
    
    Uses the HybridRetriever (BM25 + Vector + Fusion + Reranking)
    for better document ranking.
    
    Use this to:
    - Get document chunks matching the question
    - Inspect what the RAG system retrieves
    - Process context with external LLM
    - Verify document relevance
    
    Parameters:
    - question: Your query
    - top_k: Number of context chunks (default: 5)
    
    Next step: Review context, then use /query for full answer.
    """
    try:
        result = rag_service.query_with_context_only(
            question=request.question,
            top_k=request.top_k,
            company=request.company,
            document_type=request.document_type
        )
        return result

    except Exception as e:
        logger.error(
            f"Context retrieval error: {str(e)}"
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


# ============================================
# STEP 5: FULL RAG QUERY WITH ANSWER
# ============================================
@router.post(
    "/query",
    response_model=QueryResponse,
    responses={
        200: {"description": "Query result"},
        400: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
def query_rag(
    request: QueryRequest
):
    """
    Step 5: Query financial documents using full RAG pipeline.
    
    Complete Workflow:
    1. Uses HybridRetriever (combines BM25 + Vector Search)
    2. Applies Reciprocal Rank Fusion for better results
    3. Reranks documents using FinancialReranker
    4. Generates answer using Groq LLM with retrieved context
    5. Returns generated answer with source citations
    
    This endpoint provides:
    - Semantic AND keyword-based search
    - Intelligent fusion of multiple retrieval methods
    - Answer generation using Groq LLM
    - Source citations for verification
    
    Parameters:
    - question: Your financial question
    - top_k: Number of documents to use (default: 5)
    
    Complete API Workflow:
    1. /upload → Upload PDF files
    2. /ingest-trigger → Process uploaded files
    3. /documents → Verify ingestion
    4. /context → Inspect retrieved documents (optional)
    5. /query → Get full answer with LLM (THIS STEP)
    """
    try:
        result = rag_service.query(
            question=request.question,
            top_k=request.top_k,
            company=request.company,
            document_type=request.document_type
        )
        return result

    except Exception as e:
        logger.error(
            f"Query error: {str(e)}"
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


# ============================================
# ADVANCED: QUERY WITH CONTEXT AND ANSWER
# ============================================
@router.post(
    "/query-advanced",
    response_model=QueryResponse,
    responses={
        200: {"description": "Advanced query result"},
        400: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
def query_rag_advanced(
    request: QueryRequest
):
    """
    Advanced RAG endpoint returning both context chunks and generated answer.
    
    This is useful for:
    - Transparency: See what documents were retrieved
    - Verification: Check source chunks before reading answer
    - Debugging: Understand the RAG pipeline
    - Citations: Get full context for each answer
    
    Pipeline:
    1. HybridRetriever (BM25 + Vector + Fusion + Reranking)
    2. Groq LLM answer generation
    3. Source metadata extraction
    4. Context chunk compilation
    
    Parameters:
    - question: Your financial question
    - top_k: Number of documents to use (default: 5)
    
    Response includes:
    - answer: Generated answer from LLM
    - context_chunks: Individual source chunks with metadata
    - sources: Citation metadata
    - retrieved_chunks: Total chunks used
    """
    try:
        result = rag_service.query_with_context_and_answer(
            question=request.question,
            top_k=request.top_k,
            company=request.company,
            document_type=request.document_type
        )
        return result

    except Exception as e:
        logger.error(
            f"Advanced query error: {str(e)}"
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


# ============================================
# INFO: GET SYSTEM STATISTICS
# ============================================
@router.get(
    "/stats",
    responses={
        200: {"description": "System statistics"},
        500: {"model": ErrorResponse}
    }
)
def get_stats():
    """
    Get RAG system statistics.
    
    Returns:
    - total_documents: Number of unique ingested documents
    - total_chunks: Number of chunks in vector store
    """
    try:
        result = rag_service.get_stats()
        return {
            "status": "success",
            **result
        }

    except Exception as e:
        logger.error(
            f"Stats error: {str(e)}"
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )