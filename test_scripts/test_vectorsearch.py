from app.retrieval.vector_retriever import (
    VectorRetriever
)

retriever = VectorRetriever()

results = retriever.retrieve(
    "What were Apple's risk factors?"
)
docs = results["documents"][0]

for idx, doc in enumerate(docs, start=1):
    print(f"\n{'='*50}")
    print(f"DOCUMENT {idx}")
    print(f"{'='*50}")
    print(doc[:500])
