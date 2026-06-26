from app.retrieval.vector_retriever import (
    VectorRetriever
)

from app.retrieval.bm25_retriever import (
    BM25Retriever
)

from app.retrieval.fusion import (
    reciprocal_rank_fusion
)

from app.retrieval.reranker import (
    FinancialReranker
)


class HybridRetriever:

    def __init__(self):

        self.vector = VectorRetriever()

        self.bm25 = BM25Retriever()

        self.reranker = (
            FinancialReranker()
        )

    
    def retrieve(
    self,
    query,
    top_k=5,
    company=None,
    document_type=None):

        vector_results = self.vector.retrieve(
            query=query,
            top_k=20,
            company=company,
            document_type=document_type
        )

        vector_docs = (
            vector_results["documents"][0]
        )
        vector_meta = vector_results["metadatas"][0]
        metadata_lookup = {}

        for doc, meta in zip(
            vector_docs,
            vector_meta
        ):
            metadata_lookup[doc] = meta

        bm25_results = self.bm25.retrieve(
            query=query,
            top_k=20,
            company=company,
            document_type=document_type
        )

        
        # bm25_docs = [
        #     doc
        #     for doc, meta, score in bm25_results
        # ]
        bm25_docs = [
            item["content"]
            for item in bm25_results
        ]

        fused_docs = reciprocal_rank_fusion(
            vector_docs,
            bm25_docs
        )

        reranked_docs = self.reranker.rerank(
            query,
            fused_docs,
            top_k=5
        )

        return [
            {
                "content": doc,
                "metadata": metadata_lookup.get(
                    doc,
                    {}
                )
            }
            for doc in reranked_docs
]