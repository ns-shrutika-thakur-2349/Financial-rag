import logging
import os

from app.core.config import settings


LOG_DIR = "logs"

os.makedirs(LOG_DIR, exist_ok=True)

LOG_FILE = os.path.join(
    LOG_DIR,
    "financial_rag.log"
)


def setup_logger():

    logging.basicConfig(
        level=settings.LOG_LEVEL,
        format=(
            "%(asctime)s - "
            "%(name)s - "
            "%(levelname)s - "
            "%(message)s"
        ),
        handlers=[
            logging.FileHandler(LOG_FILE),
            logging.StreamHandler()
        ]
    )

    return logging.getLogger(
        "financial-rag"
    )


logger = setup_logger()