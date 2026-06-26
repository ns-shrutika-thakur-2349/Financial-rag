from app.ingestion.chroma_store import ChromaStore

store = ChromaStore()

print("Total Documents:", store.count())