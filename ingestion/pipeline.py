import logging

from config.settings import DOCUMENT_PATH
from ingestion.parser import parse_document
from ingestion.cleaner import clean_text, calculate_hash
from ingestion.chunker import create_chunks
from ingestion.embedding import generate_embeddings

from ingestion.database import (
    get_connection,
    is_processed,
    save_document,
    save_parent,
    save_children
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

SUPPORTED = {
    ".pdf", ".docx", ".xlsx", ".pptx",
    ".txt", ".md", ".html"
}


def process_file(conn, path):

    file_hash = calculate_hash(path)

    if is_processed(conn, path, file_hash):
        logging.info("Skipping unchanged: %s", path.name)
        return

    logging.info("Processing: %s", path.name)

    text = clean_text(parse_document(path))

    if not text:
        raise ValueError("No text extracted")

    chunks = list(create_chunks(text))

    if not chunks:
        raise ValueError("No chunks generated")

    metadata = {
        "source": path.name,
        "file_type": path.suffix.lower()
    }

    child_count = 0

    with conn.transaction():

        document_id = save_document(
            conn, path, file_hash
        )

        for chunk in chunks:

            parent_id = save_parent(
                conn, document_id, chunk, metadata
            )

            children = chunk["children"]

            embeddings = generate_embeddings(children)

            save_children(
                conn,
                parent_id,
                children,
                embeddings,
                metadata
            )

            child_count += len(children)

    logging.info(
        "Completed: %s | Parents: %d | Children: %d",
        path.name, len(chunks), child_count
    )


def run_pipeline():

    failed = 0

    with get_connection() as conn:

        for path in DOCUMENT_PATH.rglob("*"):

            if not path.is_file():
                continue

            if path.suffix.lower() not in SUPPORTED:
                continue

            try:
                process_file(conn, path)

            except Exception:
                logging.exception("Failed: %s", path.name)
                failed += 1

    logging.info("Pipeline completed | Failed: %d", failed)

    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    run_pipeline()
