import json
import logging
import time

from fastapi import Request
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest
from starlette.responses import Response

HTTP_REQUESTS = Counter(
    "http_requests_total", "Total de peticiones HTTP", ["service", "method", "path", "status"]
)
HTTP_DURATION = Histogram(
    "http_request_duration_seconds", "Duración de peticiones HTTP", ["service", "method", "path"]
)


class JsonTraceFormatter(logging.Formatter):
    def __init__(self, service_name: str):
        super().__init__()
        self.service_name = service_name

    def format(self, record: logging.LogRecord) -> str:
        span = trace.get_current_span()
        ctx = span.get_span_context() if span else None
        trace_id = format(ctx.trace_id, "032x") if ctx and ctx.is_valid else "0" * 32
        return json.dumps(
            {
                "timestamp": self.formatTime(record),
                "level": record.levelname,
                "service": self.service_name,
                "trace_id": trace_id,
                "message": record.getMessage(),
            },
            ensure_ascii=False,
        )


def setup_telemetry(app, service_name: str, otlp_endpoint: str, log_level: str = "INFO") -> None:
    handler = logging.StreamHandler()
    handler.setFormatter(JsonTraceFormatter(service_name))
    root = logging.getLogger()
    root.handlers = [handler]
    root.setLevel(log_level)

    resource = Resource.create({"service.name": service_name})
    provider = TracerProvider(resource=resource)
    try:
        exporter = OTLPSpanExporter(endpoint=otlp_endpoint, insecure=True)
        provider.add_span_processor(BatchSpanProcessor(exporter))
    except Exception:
        pass
    trace.set_tracer_provider(provider)
    FastAPIInstrumentor.instrument_app(app)
    HTTPXClientInstrumentor().instrument()

    @app.middleware("http")
    async def prometheus_middleware(request: Request, call_next):
        start = time.perf_counter()
        response = await call_next(request)
        elapsed = time.perf_counter() - start
        HTTP_REQUESTS.labels(service_name, request.method, request.url.path, str(response.status_code)).inc()
        HTTP_DURATION.labels(service_name, request.method, request.url.path).observe(elapsed)
        return response

    @app.get("/metrics", include_in_schema=False)
    def metrics():
        return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
