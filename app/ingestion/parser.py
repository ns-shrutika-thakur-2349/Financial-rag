from pathlib import Path
from pypdf import PdfReader


class PDFParser:

    def extract_text(
        self,
        pdf_path: str
    ) -> str:

        reader = PdfReader(pdf_path)

        text = []

        for page in reader.pages:

            page_text = page.extract_text()

            if page_text:
                text.append(page_text)

        return "\n".join(text)

    def get_filename(
        self,
        pdf_path: str
    ) -> str:

        return Path(pdf_path).stem