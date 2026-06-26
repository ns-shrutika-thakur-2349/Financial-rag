from app.ingestion.embedder import FinanceEmbedder
from app.ingestion.chroma_store import ChromaStore


class VectorRetriever:

    def __init__(self):

        self.embedder = FinanceEmbedder()
        self.store = ChromaStore()

    def retrieve(
        self,
        query,
        top_k=10,
        company=None,
        document_type=None
    ):

        query_embedding = (
            self.embedder.embed_query(query)
        )

        results = self.store.search(
            query_embedding=query_embedding,
            top_k=top_k,
            company=company,
            document_type=document_type
        )

        return results