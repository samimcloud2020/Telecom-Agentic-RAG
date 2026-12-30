import hashlib
import re


def calculate_hash(file_path):

    sha = hashlib.sha256()

    with open(file_path, "rb") as file:
        for block in iter(lambda: file.read(65536), b""):
            sha.update(block)

    return sha.hexdigest()


def clean_text(text):

    text = text.replace("\x00", "")
    text = text.replace("\r\n", "\n")

    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()
