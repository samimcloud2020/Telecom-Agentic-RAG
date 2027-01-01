FROM python:3.11-slim

WORKDIR /app

ENV PYTHONUNBUFFERED=1
ENV RAGAS_DO_NOT_TRACK=true
ENV LANGCHAIN_TRACING_V2=false

RUN pip install --no-cache-dir \
    "ragas==0.2.15" \
    "langchain-ollama==0.3.10" \
    "langchain<1" \
    "langchain-core<1" \
    "langchain-community<0.4" \
    "langchain-openai<1" \
    "datasets<4"

RUN pip check

CMD ["python", "evaluate.py"]
