from langchain_text_splitters import RecursiveCharacterTextSplitter


class FinancialChunker:

    def __init__(self):

        self.splitter = (
            RecursiveCharacterTextSplitter(
                chunk_size=1200,
                chunk_overlap=200,
                separators=[
                    "\n\n",
                    "\n",
                    ".",
                    " "
                ]
            )
        )

    def split(
        self,
        text: str
    ):

        return self.splitter.split_text(
            text
        )