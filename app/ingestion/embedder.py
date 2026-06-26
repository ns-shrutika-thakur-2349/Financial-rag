from sentence_transformers import (
    SentenceTransformer
)

from app.core.config import settings


class FinanceEmbedder:

    def __init__(self):

        self.model = (
            SentenceTransformer(
                settings.EMBEDDING_MODEL
            )
        )

    def embed_documents(
        self,
        documents
    ):

        embeddings = self.model.encode(
            documents,
            normalize_embeddings=True,
            show_progress_bar=True
        )

        return embeddings.tolist()

    def embed_query(
        self,
        query
    ):

        embedding = self.model.encode(
            query,
            normalize_embeddings=True
        )

        return embedding.tolist()