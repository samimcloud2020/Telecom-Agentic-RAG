import os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

DB_CONFIG = {
    "host": os.environ["DB_HOST"],
    "port": int(os.environ["DB_PORT"]),
    "dbname": os.environ["DB_NAME"],
    "user": os.environ["DB_USER"],
    "password": os.environ["POSTGRES_PASSWORD"]
}

DOCUMENT_PATH = Path(os.environ["DOCUMENT_PATH"])
MODEL_NAME = os.environ["MODEL_NAME"]

PARENT_SIZE = int(os.environ["PARENT_CHUNK_SIZE"])
CHILD_SIZE = int(os.environ["CHILD_CHUNK_SIZE"])
OVERLAP = int(os.environ["CHUNK_OVERLAP"])
BATCH_SIZE = int(os.environ["BATCH_SIZE"])

RERANKER_MODEL = os.environ["RERANKER_MODEL"]
RERANKER_TOP_K = int(os.environ["RERANKER_TOP_K"])
RERANKER_BATCH_SIZE = int(os.environ["RERANKER_BATCH_SIZE"])
RETRIEVAL_TOP_K = int(os.environ["RETRIEVAL_TOP_K"])

RELEVANCE_THRESHOLD = float(os.environ["RELEVANCE_THRESHOLD"])
MAX_CONTEXT_CHUNKS = int(os.environ["MAX_CONTEXT_CHUNKS"])
MAX_RETRIEVAL_RETRIES = int(os.environ["MAX_RETRIEVAL_RETRIES"])

OLLAMA_BASE_URL = os.environ["OLLAMA_BASE_URL"]
OLLAMA_MODEL = os.environ["OLLAMA_MODEL"]
OLLAMA_TEMPERATURE = float(os.environ["OLLAMA_TEMPERATURE"])
OLLAMA_MAX_TOKENS = int(os.environ["OLLAMA_MAX_TOKENS"])
OLLAMA_CONTEXT_SIZE = int(os.environ["OLLAMA_CONTEXT_SIZE"])
OLLAMA_NUM_THREADS = int(os.environ["OLLAMA_NUM_THREADS"])

VALKEY_HOST = os.environ["VALKEY_HOST"]
VALKEY_PORT = int(os.environ["VALKEY_PORT"])
VALKEY_DB = int(os.environ["VALKEY_DB"])
SESSION_TTL = int(os.environ["SESSION_TTL"])
MAX_HISTORY_TURNS = int(os.environ["MAX_HISTORY_TURNS"])

LONG_TERM_MEMORY_DAYS = int(
    os.environ["LONG_TERM_MEMORY_DAYS"]
)

LONG_TERM_MEMORY_LIMIT = int(
    os.environ["LONG_TERM_MEMORY_LIMIT"]
)

API_KEY = os.environ["API_KEY"]
API_HOST = os.environ["API_HOST"]
API_PORT = int(os.environ["API_PORT"])
API_USER_ID = os.environ["API_USER_ID"]
API_ACCESS_GROUP = os.environ["API_ACCESS_GROUP"]

JWT_SECRET = os.environ["JWT_SECRET"]
JWT_ALGORITHM = os.environ["JWT_ALGORITHM"]
JWT_EXPIRE_MINUTES = int(os.environ["JWT_EXPIRE_MINUTES"])
JWT_ISSUER = os.environ["JWT_ISSUER"]
JWT_AUDIENCE = os.environ["JWT_AUDIENCE"]

RATE_LIMIT_REQUESTS = int(os.environ["RATE_LIMIT_REQUESTS"])
RATE_LIMIT_WINDOW = int(os.environ["RATE_LIMIT_WINDOW"])
LOGIN_RATE_LIMIT = int(os.environ["LOGIN_RATE_LIMIT"])
