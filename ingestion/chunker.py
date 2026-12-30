from transformers import AutoTokenizer
from langchain_text_splitters import RecursiveCharacterTextSplitter

from config.settings import (
    MODEL_NAME,
    PARENT_SIZE,
    CHILD_SIZE,
    OVERLAP
)

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)


def token_count(text):
    return len(
        tokenizer.encode(
            text,
            add_special_tokens=False
        )
    )


parent_splitter = RecursiveCharacterTextSplitter(
    chunk_size=PARENT_SIZE,
    chunk_overlap=0,
    length_function=token_count
)

child_splitter = RecursiveCharacterTextSplitter(
    chunk_size=CHILD_SIZE,
    chunk_overlap=OVERLAP,
    length_function=token_count
)


def create_chunks(text):

    parents = parent_splitter.split_text(text)

    for index, parent in enumerate(parents):

        children = child_splitter.split_text(parent)

        yield {
            "parent_index": index,
            "parent_text": parent,
            "children": children
        }
