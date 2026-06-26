from app.retrieval.bm25_retriever import (
    BM25Retriever
)

retriever = BM25Retriever()

results = retriever.retrieve(
    "Apple risk factors"
)

for doc, score in results[:5]:

    print("\n")
    print(score)
    print(doc[:300])