from app.retrieval.hybrid_retriever import HybridRetriever
from app.llm.generator import generate_answer

retriever = HybridRetriever()

query = "What were Apple's risk factors?"

contexts = retriever.retrieve(query)

answer = generate_answer(
    query,
    contexts
)

print("\nANSWER:\n")
print(answer)