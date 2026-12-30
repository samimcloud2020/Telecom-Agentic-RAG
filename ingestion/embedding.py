import torch

from functools import lru_cache
from sentence_transformers import SentenceTransformer

from config.settings import MODEL_NAME, BATCH_SIZE


@lru_cache(maxsize=1)
def load_model():

    device = "cuda" if torch.cuda.is_available() else "cpu"

    print(f"Embedding device: {device}")

    model = SentenceTransformer(
        MODEL_NAME,
        device=device
    )

    if device == "cuda":
        model.half()

    return model


def generate_embeddings(texts):

    model = load_model()

    embeddings = model.encode(
        texts,
        batch_size=BATCH_SIZE,
        normalize_embeddings=True,
        show_progress_bar=False,
        convert_to_numpy=True
    )

    return embeddings.astype("float32")
