import time

from fastapi import Request
from fastapi.responses import Response

from prometheus_client import (
    Counter,
    Histogram,
    Gauge,
    generate_latest,
    CONTENT_TYPE_LATEST
)


HTTP_REQUESTS = Counter(
    "rag_http_requests",
    "Total HTTP requests",
    ["method", "endpoint", "status"]
)


HTTP_LATENCY = Histogram(
    "rag_http_request_duration_seconds",
    "HTTP request latency",
    ["endpoint"],
    buckets=(
        0.1, 0.5, 1, 2, 5,
        10, 20, 30, 60,
        120, 300, 600
    )
)


ACTIVE_REQUESTS = Gauge(
    "rag_active_requests",
    "Currently active requests"
)


RAG_QUERIES = Counter(
    "rag_queries",
    "Total RAG chat requests",
    ["status"]
)


RAG_LATENCY = Histogram(
    "rag_pipeline_duration_seconds",
    "End-to-end RAG pipeline latency",
    buckets=(
        1, 2, 5, 10, 20,
        30, 60, 120, 300, 600
    )
)


RAG_RETRIES = Counter(
    "rag_query_rewrites",
    "Total query rewriting retries"
)


MEMORY_USAGE = Counter(
    "rag_long_term_memory_usage",
    "Long-term memory recalls used"
)


def record_rag_metrics(result, duration):

    RAG_QUERIES.labels(
        status=result.get("status", "unknown")
    ).inc()

    RAG_LATENCY.observe(duration)

    RAG_RETRIES.inc(
        result.get("retry_count", 0)
    )

    if result.get("long_term_memory_used", False):
        MEMORY_USAGE.inc()


def setup_monitoring(app):

    @app.middleware("http")
    async def monitor_requests(
        request: Request,
        call_next
    ):

        if request.url.path == "/metrics":
            return await call_next(request)

        start = time.perf_counter()

        ACTIVE_REQUESTS.inc()

        status = 500

        try:

            response = await call_next(request)

            status = response.status_code

            return response

        finally:

            route = request.scope.get("route")

            endpoint = getattr(
                route,
                "path",
                "unmatched"
            )

            HTTP_REQUESTS.labels(
                method=request.method,
                endpoint=endpoint,
                status=str(status)
            ).inc()

            HTTP_LATENCY.labels(
                endpoint=endpoint
            ).observe(
                time.perf_counter() - start
            )

            ACTIVE_REQUESTS.dec()


    @app.get("/metrics", include_in_schema=False)
    def metrics():

        return Response(
            content=generate_latest(),
            media_type=CONTENT_TYPE_LATEST
        )
