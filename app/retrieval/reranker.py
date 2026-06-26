from sentence_transformers import (
    CrossEncoder
)


class FinancialReranker:

    def __init__(self):

        self.model = CrossEncoder(
            "BAAI/bge-reranker-v2-m3"
        )

    def rerank(
        self,
        query,
        docs,
        top_k=5
    ):

        pairs = [
            (query, doc)
            for doc in docs
        ]

        scores = self.model.predict(
            pairs
        )

        ranked = sorted(
            zip(
                docs,
                scores
            ),
            key=lambda x: x[1],
            reverse=True
        )

        return [
            doc
            for doc, _
            in ranked[:top_k]
        ]