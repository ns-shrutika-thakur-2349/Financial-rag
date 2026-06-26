# import uuid

# from app.ingestion.parser import (
#     PDFParser
# )

# from app.ingestion.chunker import (
#     FinancialChunker
# )

# from app.ingestion.metadata import (
#     MetadataBuilder
# )

# from app.ingestion.embedder import (
#     FinanceEmbedder
# )

# from app.ingestion.chroma_store import (
#     ChromaStore
# )

# from app.core.logger import logger


# class IngestionPipeline:

#     def __init__(self):

#         self.parser = PDFParser()

#         self.chunker = FinancialChunker()

#         self.embedder = FinanceEmbedder()

#         self.store = ChromaStore()

#     def ingest_pdf(
#         self,
#         pdf_path,
#         company,
#         document_type
#     ):

#         logger.info(
#             f"Processing {pdf_path}"
#         )

#         text = (
#             self.parser.extract_text(
#                 pdf_path
#             )
#         )

#         chunks = (
#             self.chunker.split(text)
#         )

#         logger.info(
#             f"Created {len(chunks)} chunks"
#         )

#         embeddings = (
#             self.embedder.embed_documents(
#                 chunks
#             )
#         )

#         ids = []

#         metadata_list = []

#         for idx, chunk in enumerate(
#             chunks
#         ):

#             ids.append(
#                 str(uuid.uuid4())
#             )

#             metadata = (
#                 MetadataBuilder.build(
#                     company=company,
#                     document_type=document_type,
#                     source_file=pdf_path,
#                     chunk_id=idx
#                 )
#             )

#             metadata_list.append(
#                 metadata
#             )

#         self.store.add_documents(
#             ids=ids,
#             documents=chunks,
#             embeddings=embeddings,
#             metadatas=metadata_list
#         )

#         logger.info(
#             f"Stored {len(chunks)} chunks"
#         )

#         logger.info(
#             f"Collection Count: "
#             f"{self.store.count()}"
#         )


import uuid
import pickle
import os

from app.ingestion.parser import PDFParser
from app.ingestion.chunker import FinancialChunker
from app.ingestion.metadata import MetadataBuilder
from app.ingestion.embedder import FinanceEmbedder
from app.ingestion.chroma_store import ChromaStore
from app.core.logger import logger


class IngestionPipeline:

    def __init__(self):

        self.parser = PDFParser()
        self.chunker = FinancialChunker()
        self.embedder = FinanceEmbedder()
        self.store = ChromaStore()

    def ingest_pdf(
    self,
    pdf_path,
    company,
    document_type
    ):

        normalized_path = (
            os.path.normpath(pdf_path)
            .replace("\\", "/")
        )

        logger.info(
            f"Processing {normalized_path}"
        )

        # Duplicate check
        if self.store.document_exists(
            normalized_path
        ):

            logger.warning(
                f"Document already ingested: "
                f"{normalized_path}"
            )

            raise ValueError(
                f"Document already ingested: "
                f"{normalized_path}"
            )

        # Extract text
        text = self.parser.extract_text(
            pdf_path
        )

        # Chunk document
        chunks = self.chunker.split(
            text
        )

        logger.info(
            f"Created {len(chunks)} chunks"
        )

        # Generate embeddings
        embeddings = (
            self.embedder.embed_documents(
                chunks
            )
        )

        ids = []
        metadata_list = []

        for idx, chunk in enumerate(
            chunks
        ):

            ids.append(
                str(uuid.uuid4())
            )

            metadata = (
                MetadataBuilder.build(
                    company=company,
                    document_type=document_type,
                    source_file=normalized_path,
                    chunk_id=idx
                )
            )

            metadata_list.append(
                metadata
            )

        # Save BM25 data
        os.makedirs(
            "data/processed",
            exist_ok=True
        )

        with open(
            "data/processed/documents.pkl",
            "wb"
        ) as f:

            pickle.dump(
                {
                    "documents": chunks,
                    "metadatas": metadata_list
                },
                f
            )

        logger.info(
            "Saved chunks for BM25"
        )

        # Store in Chroma
        self.store.add_documents(
            ids=ids,
            documents=chunks,
            embeddings=embeddings,
            metadatas=metadata_list
        )

        logger.info(
            f"Stored {len(chunks)} chunks"
        )

        logger.info(
            f"Collection Count: "
            f"{self.store.count()}"
        )