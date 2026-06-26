from app.ingestion.ingest_pipeline import (
    IngestionPipeline
)


def main():

    pipeline = (
        IngestionPipeline()
    )

    pipeline.ingest_pdf(
        pdf_path="data/raw/Apple.pdf",
        company="Apple",
        document_type="10-K"
    )


if __name__ == "__main__":

    main()