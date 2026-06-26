from app.retrieval.hybrid_retriever import (
    HybridRetriever
)

retriever = HybridRetriever()

results = retriever.retrieve(
    "What were Apple's risk factors?"
)

for idx, doc in enumerate(
    results,
    start=1
):

    print(
        f"\n==== DOC {idx} ====\n"
    )

    print(doc[:500])
    