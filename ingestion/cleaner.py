import hashlib
import re

from security.rag_security import (
    is_safe_context,
    normalize_text
)


def calculate_hash(file_path):

    sha = hashlib.sha256()

    with open(file_path, "rb") as file:

        for block in iter(
            lambda: file.read(65536),
            b""
        ):
            sha.update(block)

    return sha.hexdigest()


def clean_text(text):

    text = normalize_text(text)

    if not is_safe_context(text):

        raise ValueError(
            "Document rejected: suspicious instructions detected"
        )

    text = text.replace("\x00", "")

    text = text.replace("\r\n", "\n")

    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()
