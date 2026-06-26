from datetime import datetime


class MetadataBuilder:

    @staticmethod
    def build(
        company: str,
        document_type: str,
        source_file: str,
        chunk_id: int
    ):

        return {
            "company": company,
            "document_type": document_type,
            "source_file": source_file,
            "chunk_id": chunk_id,
            "ingested_at": str(
                datetime.utcnow()
            )
        }