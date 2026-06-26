import chromadb

from app.core.config import settings


class ChromaStore:

    def __init__(self):

        self.client = (
            chromadb.PersistentClient(
                path=settings.CHROMA_DB_PATH
            )
        )

        self.collection = (
            self.client.get_or_create_collection(
                name="financial_docs"
            )
        )

    def add_documents(
        self,
        ids,
        documents,
        embeddings,
        metadatas
    ):

        self.collection.add(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas
        )

    def document_exists(
        self,
        source_file: str
    ):
        result = self.collection.get(
            where={
                "source_file": source_file
            }
        )

        return len(result["ids"]) > 0

    def count(self):

        return self.collection.count()
    

    def search(
    self,
    query_embedding,
    top_k=10,
    company=None,
    document_type=None
    ):

        conditions = []

        if company:
            conditions.append({
                "company": company
            })

        if document_type:
            conditions.append({
                "document_type": document_type
            })

        where_filter = None

        if len(conditions) == 1:
            where_filter = conditions[0]

        elif len(conditions) > 1:
            where_filter = {
                "$and": conditions
            }

        query_params = {
            "query_embeddings": [query_embedding],
            "n_results": top_k,
            "include": [
                "documents",
                "metadatas",
                "distances"
            ]
        }

        if where_filter:
            query_params["where"] = where_filter

        return self.collection.query(**query_params)

    def get_all_documents(self):
        """Retrieve all documents with metadata."""
        try:
            all_docs = self.collection.get(
                include=["metadatas", "documents"]
            )
            return all_docs
        except Exception as e:
            return {"ids": [], "metadatas": [], "documents": []}

    def get_by_company(
        self,
        company: str
    ):
        """Filter documents by company."""
        try:
            results = self.collection.get(
                where={"company": company},
                include=["metadatas", "documents"]
            )
            return results
        except Exception as e:
            return {"ids": [], "metadatas": [], "documents": []}