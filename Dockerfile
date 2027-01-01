# Frontend build
FROM node:22-alpine AS frontend

WORKDIR /frontend

COPY frontend/package*.json ./

RUN npm ci

COPY frontend/ ./

RUN npm run build && \
    cp index.html style.css dist/


# Backend
FROM python:3.14-slim

WORKDIR /app

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV HF_HOME=/app/models
ENV OMP_NUM_THREADS=3
ENV MKL_NUM_THREADS=3
ENV TOKENIZERS_PARALLELISM=false

RUN apt-get update && apt-get install -y \
    libgl1 \
    libglib2.0-0 \
    libgomp1 \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY api/ api/
COPY agent/ agent/
COPY config/ config/
COPY ingestion/ ingestion/
COPY retrieval/ retrieval/
COPY rag/ rag/
COPY llm/ llm/
COPY memory/ memory/
COPY security/ security/
COPY monitoring/ monitoring/

COPY web.py .

COPY --from=frontend /frontend/dist/ /app/static/

RUN useradd -m -u 10001 appuser && \
    mkdir -p /app/models && \
    chown -R appuser:appuser /app/models

USER appuser

EXPOSE 8000

CMD ["uvicorn", "web:app", \
     "--host", "0.0.0.0", \
     "--port", "8000", \
     "--workers", "1"]
