# import pickle

# from rank_bm25 import BM25Okapi


# class BM25Retriever:

#     def __init__(self):

#         with open(
#             "data/processed/documents.pkl",
#             "rb"
#         ) as f:
#             self.documents = pickle.load(f)

#         tokenized_docs = [
#             doc.split()
#             for doc in self.documents
#         ]

#         self.bm25 = BM25Okapi(
#             tokenized_docs
#         )

#     def retrieve(
#         self,
#         query,
#         top_k=10
#     ):

#         scores = self.bm25.get_scores(
#             query.split()
#         )

#         ranked = sorted(
#             zip(
#                 self.documents,
#                 scores
#             ),
#             key=lambda x: x[1],
#             reverse=True
#         )

#         return ranked[:top_k]
import pickle
from rank_bm25 import BM25Okapi


class BM25Retriever:

    def __init__(self):

        with open(
            "data/processed/documents.pkl",
            "rb"
        ) as f:

            data = pickle.load(f)

        self.documents = data["documents"]
        self.metadatas = data["metadatas"]

        tokenized_docs = [
            doc.split()
            for doc in self.documents
        ]

        self.bm25 = BM25Okapi(
            tokenized_docs
        )

    def retrieve(
        self,
        query,
        top_k=10,
        company=None,
        document_type=None
    ):

        scores = self.bm25.get_scores(
            query.split()
        )

        ranked = sorted(
            zip(
                self.documents,
                self.metadatas,
                scores
            ),
            key=lambda x: x[2],
            reverse=True
        )

        if company:

            ranked = [
                item
                for item in ranked
                if item[1].get(
                    "company",
                    ""
                ).lower() == company.lower()
            ]

        if document_type:

            ranked = [
                item
                for item in ranked
                if item[1].get(
                    "document_type",
                    ""
                ).lower() == document_type.lower()
            ]

        return [
            {
                "content": doc,
                "metadata": meta,
                "score": score
            }
            for doc, meta, score in ranked[:top_k]
        ]