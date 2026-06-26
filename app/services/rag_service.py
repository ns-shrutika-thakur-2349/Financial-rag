# from app.ingestion.embedder import FinanceEmbedder
# from app.ingestion.chroma_store import ChromaStore
# from app.core.logger import logger


# class RAGService:

#     def __init__(self):
#         self.embedder = FinanceEmbedder()
#         self.store = ChromaStore()

#     def query(
#         self,
#         question: str,
#         top_k: int = 5
#     ):
#         """Query the financial documents using RAG."""
#         try:
#             query_embedding = (
#                 self.embedder.embed_query(question)
#             )

#             results = self.store.search(
#                 query_embedding=query_embedding,
#                 top_k=top_k
#             )

#             documents = results.get(
#                 "documents",
#                 [[]]
#             )[0]

#             metadatas = results.get(
#                 "metadatas",
#                 [[]]
#             )[0]

#             if not documents:
#                 return {
#                     "question": question,
#                     "answer": "No relevant documents found.",
#                     "sources": []
#                 }

#             context = "\n\n".join(documents)

#             sources = [
#                 {
#                     "company": m.get("company"),
#                     "document_type": m.get("document_type"),
#                     "source_file": m.get("source_file")
#                 }
#                 for m in metadatas
#             ]

#             logger.info(
#                 f"Query: {question}, "
#                 f"Retrieved {len(documents)} chunks"
#             )

#             return {
#                 "question": question,
#                 "answer": context,
#                 "sources": sources
#             }

#         except Exception as e:
#             logger.error(
#                 f"Error querying: {str(e)}"
#             )
#             raise

#     def get_stats(self):
#         """
#         Get collection statistics.

#         total_documents = unique source files
#         total_chunks = total vectors stored in Chroma
#         """
#         try:
#             all_docs = self.store.get_all_documents()

#             metadatas = all_docs.get(
#                 "metadatas",
#                 []
#             )

#             ids = all_docs.get(
#                 "ids",
#                 []
#             )

#             unique_files = {
#                 meta.get("source_file", "")
#                 .replace("\\", "/")
#                 .split("/")[-1]
#                 for meta in metadatas
#                 if meta.get("source_file")
#             }

#             return {
#                 "total_documents": len(unique_files),
#                 "total_chunks": len(ids)
#             }

#         except Exception as e:
#             logger.error(
#                 f"Error getting stats: {str(e)}"
#             )
#             raise

#     def get_context_only(
#         self,
#         question: str,
#         top_k: int = 5
#     ):
#         """Retrieve context without generating an answer."""
#         try:

#             query_embedding = (
#                 self.embedder.embed_query(question)
#             )

#             # fetch extra results
#             results = self.store.search(
#                 query_embedding=query_embedding,
#                 top_k=top_k * 3
#             )

#             documents = results.get(
#                 "documents",
#                 [[]]
#             )[0]

#             metadatas = results.get(
#                 "metadatas",
#                 [[]]
#             )[0]

#             ids = results.get(
#                 "ids",
#                 [[]]
#             )[0]

#             contexts = []
#             seen_chunks = set()

#             for doc, meta, doc_id in zip(
#                 documents,
#                 metadatas,
#                 ids
#             ):

#                 key = (
#                     meta.get("source_file"),
#                     meta.get("chunk_id")
#                 )

#                 if key in seen_chunks:
#                     continue

#                 seen_chunks.add(key)

#                 contexts.append({
#                     "content": doc,
#                     "metadata": {
#                         "id": doc_id,
#                         "company": meta.get("company"),
#                         "document_type": meta.get(
#                             "document_type"
#                         ),
#                         "source_file": meta.get(
#                             "source_file"
#                         ),
#                         "chunk_id": meta.get(
#                             "chunk_id"
#                         ),
#                         "ingested_at": meta.get(
#                             "ingested_at"
#                         )
#                     }
#                 })

#                 # stop once we have requested count
#                 if len(contexts) >= top_k:
#                     break

#             logger.info(
#                 f"Context retrieval: {question}, "
#                 f"Retrieved {len(contexts)} unique chunks"
#             )

#             return {
#                 "question": question,
#                 "context_count": len(contexts),
#                 "contexts": contexts
#             }

#         except Exception as e:
#             logger.error(
#                 f"Error retrieving context: {str(e)}"
#             )
#             raise

#     def list_all_documents(self):
#         """
#         List unique documents instead of chunks.
#         """

#         try:
#             all_docs = self.store.get_all_documents()

#             metadatas = all_docs.get(
#                 "metadatas",
#                 []
#             )

#             document_map = {}

#             for metadata in metadatas:

#                 source_file = metadata.get(
#                     "source_file",
#                     "unknown"
#                 )

#                 # Normalize path separators
#                 source_file = (
#                     source_file
#                     .replace("\\", "/")
#                     .split("/")[-1]
#                 )

#                 if source_file not in document_map:

#                     document_map[source_file] = {
#                         "company": metadata.get(
#                             "company"
#                         ),
#                         "document_type": metadata.get(
#                             "document_type"
#                         ),
#                         "source_file": source_file,
#                         "ingested_at": metadata.get(
#                             "ingested_at"
#                         ),
#                         "chunk_count": 1
#                     }

#                 else:

#                     document_map[source_file][
#                         "chunk_count"
#                     ] += 1

#             documents = list(
#                 document_map.values()
#             )

#             logger.info(
#                 f"Listed {len(documents)} unique documents"
#             )

#             return {
#                 "status": "success",
#                 "total_documents": len(
#                     documents
#                 ),
#                 "documents": documents
#             }

#         except Exception as e:
#             logger.error(
#                 f"Error listing documents: {str(e)}"
#             )
#             raise


from app.retrieval.hybrid_retriever import HybridRetriever
from app.llm.generator import generate_answer
from app.ingestion.embedder import FinanceEmbedder
from app.ingestion.chroma_store import ChromaStore
from app.core.logger import logger


class RAGService:

    def __init__(self):
        self.embedder = FinanceEmbedder()
        self.store = ChromaStore()
        # Initialize the advanced hybrid retriever
        self.retriever = HybridRetriever()

    def query(
    self,
    question: str,
    top_k: int = 5,
    company: str | None = None,
    document_type: str | None = None):
        """
        Query financial documents using full RAG pipeline.
        
        Steps:
        1. Uses HybridRetriever (BM25 + Vector + Fusion + Reranking)
        2. Generates answer using Groq LLM
        3. Returns both answer and sources
        """
        try:
            # Step 1: Use hybrid retrieval for better document ranking
            retrieved_docs = self.retriever.retrieve(
                query=question,
                top_k=top_k,
                company=company,
                document_type=document_type
            )
            
            # Step 2: Extract document texts for answer generation
            contexts = [
                doc if isinstance(doc, str) else doc.get("content", "")
                for doc in retrieved_docs
            ]
            
            if not contexts:
                return {
                    "question": question,
                    "answer": "No relevant documents found.",
                    "sources": [],
                    "retrieved_chunks": 0
                }
            
            # Step 3: Generate answer using LLM with retrieved context
            answer = generate_answer(
                question=question,
                contexts=contexts
            )
            
            # Step 4: Get metadata for sources (from vector store)
            sources = []

            for item in retrieved_docs:

                meta = item.get("metadata", {})

                if meta:

                    sources.append({
                        "company": meta.get("company"),
                        "document_type": meta.get("document_type"),
                        "source_file": meta.get("source_file"),
                        "chunk_id": meta.get("chunk_id"),
                        "ingested_at": meta.get("ingested_at")
                    })
            sources = list({
                (
                    s["source_file"],
                    s["chunk_id"]
                ): s
                for s in sources
            }.values())
            
            logger.info(
                f"Query: {question}, "
                f"Retrieved {len(contexts)} chunks, "
                f"Generated answer via LLM"
            )
            
            return {
                "question": question,
                "answer": answer,
                "sources": sources,
                "retrieved_chunks": len(contexts)
            }
        
        except Exception as e:
            logger.error(
                f"Error querying: {str(e)}"
            )
            raise

    

    def query_with_context_only(
    self,
    question: str,
    top_k: int = 5,
    company: str | None = None,
    document_type: str | None = None):
        try:

            query_embedding = (
                self.embedder.embed_query(question)
            )

            results = self.store.search(
                query_embedding=query_embedding,
                top_k=top_k * 3,
                company=company,
                document_type=document_type
            )

            documents = results.get(
                "documents",
                [[]]
            )[0]

            metadatas = results.get(
                "metadatas",
                [[]]
            )[0]

            ids = results.get(
                "ids",
                [[]]
            )[0]

            contexts = []
            seen_chunks = set()

            for doc, meta, doc_id in zip(
                documents,
                metadatas,
                ids
            ):

                key = (
                    meta.get("source_file"),
                    meta.get("chunk_id")
                )

                if key in seen_chunks:
                    continue

                seen_chunks.add(key)

                contexts.append({
                    "content": doc,
                    "metadata": {
                        "id": doc_id,
                        "company": meta.get("company"),
                        "document_type": meta.get("document_type"),
                        "source_file": meta.get("source_file"),
                        "chunk_id": meta.get("chunk_id"),
                        "ingested_at": meta.get("ingested_at")
                    }
                })

                if len(contexts) >= top_k:
                    break

            return {
                "question": question,
                "context_count": len(contexts),
                "contexts": contexts
            }

        except Exception as e:
            logger.error(
                f"Error retrieving context: {str(e)}"
            )
            raise

    def query_with_context_and_answer(
        self,
        question: str,
        top_k: int = 5,
        company: str | None = None,
        document_type: str | None = None
    ):
        """
        Advanced RAG endpoint returning both context chunks and generated answer.
        Useful for transparency and verification.
        """
        try:
            # Get retrieved documents
            retrieved_docs = self.retriever.retrieve(
                query=question,
                top_k=top_k,
                company=company,
                document_type=document_type
            )
            contexts = [
                item["content"]
                for item in retrieved_docs[:top_k]
            ]
            
            if not contexts:
                return {
                    "question": question,
                    "answer": "No relevant documents found.",
                    "context_chunks": [],
                    "sources": [],
                    "retrieved_chunks": 0
                }
            
            # Generate answer
            answer = generate_answer(
                question=question,
                contexts=contexts
            )
            
            # Get sources
            sources = []

            for item in retrieved_docs:

                meta = item.get("metadata", {})

                if meta:

                    sources.append({
                        "company": meta.get("company"),
                        "document_type": meta.get("document_type"),
                        "source_file": meta.get("source_file"),
                        "chunk_id": meta.get("chunk_id"),
                        "ingested_at": meta.get("ingested_at")
                    })

            sources = list({
                (
                    s["source_file"],
                    s["chunk_id"]
                ): s
                for s in sources
            }.values())
            
            # Format context chunks with metadata
            context_chunks = [
                {
                    "rank": idx + 1,
                    "content": content,
                    "source": sources[idx] if idx < len(sources) else {}
                }
                for idx, content in enumerate(contexts)
            ]
            
            logger.info(
                f"Advanced query: {question}, "
                f"Retrieved {len(contexts)} chunks with answer"
            )
            
            return {
                "question": question,
                "answer": answer,
                "context_chunks": context_chunks,
                "sources": sources,
                "retrieved_chunks": len(contexts)
            }
        
        except Exception as e:
            logger.error(
                f"Error in advanced query: {str(e)}"
            )
            raise

    def _extract_sources(
        self,
        question: str,
        top_k: int,
        company: str | None = None,
        document_type: str | None = None):
        """
        Extract source metadata from vector store for citation purposes.
        """
        try:
            query_embedding = (
                self.embedder.embed_query(question)
            )
            
            results = self.store.search(
                query_embedding=query_embedding,
                top_k=top_k,
                company=company,
                document_type=document_type
            )
            
            metadatas = results.get("metadatas", [[]])[0]
            
            sources = [
                {
                    "company": m.get("company"),
                    "document_type": m.get("document_type"),
                    "source_file": m.get("source_file"),
                    "chunk_id": m.get("chunk_id"),
                    "ingested_at": m.get("ingested_at")
                }
                for m in metadatas
            ]
            
            return sources
        
        except Exception as e:
            logger.warning(f"Could not extract sources: {str(e)}")
            return []

    def get_stats(self):
        """
        Get collection statistics.
        
        total_documents = unique source files
        total_chunks = total vectors stored in Chroma
        """
        try:
            all_docs = self.store.get_all_documents()

            metadatas = all_docs.get(
                "metadatas",
                []
            )

            ids = all_docs.get(
                "ids",
                []
            )

            unique_files = {
                meta.get("source_file", "")
                .replace("\\", "/")
                .split("/")[-1]
                for meta in metadatas
                if meta.get("source_file")
            }

            return {
                "total_documents": len(unique_files),
                "total_chunks": len(ids)
            }

        except Exception as e:
            logger.error(
                f"Error getting stats: {str(e)}"
            )
            raise

    def get_context_only(
            self,
            question: str,
            top_k: int = 5,
            company: str | None = None,
            document_type: str | None = None
    ):
        """
        Retrieve context without generating an answer.
        
        (Kept for backward compatibility)
        """
        try:
            query_embedding = (
                self.embedder.embed_query(question)
            )

            # fetch extra results
            results = self.store.search(
                query_embedding=query_embedding,
                top_k=top_k * 3,
                company=company,
                document_type=document_type
            )

            documents = results.get(
                "documents",
                [[]]
            )[0]

            metadatas = results.get(
                "metadatas",
                [[]]
            )[0]

            ids = results.get(
                "ids",
                [[]]
            )[0]

            contexts = []
            seen_chunks = set()

            for doc, meta, doc_id in zip(
                documents,
                metadatas,
                ids
            ):

                key = (
                    meta.get("source_file"),
                    meta.get("chunk_id")
                )

                if key in seen_chunks:
                    continue

                seen_chunks.add(key)

                contexts.append({
                    "content": doc,
                    "metadata": {
                        "id": doc_id,
                        "company": meta.get("company"),
                        "document_type": meta.get(
                            "document_type"
                        ),
                        "source_file": meta.get(
                            "source_file"
                        ),
                        "chunk_id": meta.get(
                            "chunk_id"
                        ),
                        "ingested_at": meta.get(
                            "ingested_at"
                        )
                    }
                })

                # stop once we have requested count
                if len(contexts) >= top_k:
                    break

            logger.info(
                f"Context retrieval: {question}, "
                f"Retrieved {len(contexts)} unique chunks"
            )

            return {
                "question": question,
                "context_count": len(contexts),
                "contexts": contexts
            }

        except Exception as e:
            logger.error(
                f"Error retrieving context: {str(e)}"
            )
            raise

    def list_all_documents(self):
        """
        List unique documents instead of chunks.
        """

        try:
            all_docs = self.store.get_all_documents()

            metadatas = all_docs.get(
                "metadatas",
                []
            )

            document_map = {}

            for metadata in metadatas:

                source_file = metadata.get(
                    "source_file",
                    "unknown"
                )

                # Normalize path separators
                source_file = (
                    source_file
                    .replace("\\", "/")
                    .split("/")[-1]
                )

                if source_file not in document_map:

                    document_map[source_file] = {
                        "company": metadata.get(
                            "company"
                        ),
                        "document_type": metadata.get(
                            "document_type"
                        ),
                        "source_file": source_file,
                        "ingested_at": metadata.get(
                            "ingested_at"
                        ),
                        "chunk_count": 1
                    }

                else:

                    document_map[source_file][
                        "chunk_count"
                    ] += 1

            documents = list(
                document_map.values()
            )

            logger.info(
                f"Listed {len(documents)} unique documents"
            )

            return {
                "status": "success",
                "total_documents": len(
                    documents
                ),
                "documents": documents
            }

        except Exception as e:
            logger.error(
                f"Error listing documents: {str(e)}"
            )
            raise