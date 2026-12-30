from functools import lru_cache
from docling.document_converter import DocumentConverter


@lru_cache(maxsize=1)
def get_converter():
    return DocumentConverter()


def parse_document(file_path):
    if file_path.suffix.lower() in {".txt", ".md"}:
        return file_path.read_text(encoding="utf-8")

    converter = get_converter()
    result = converter.convert(str(file_path))

    return result.document.export_to_markdown()
