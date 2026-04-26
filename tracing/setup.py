import functools
from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter

# ---- Setup tracing (call this once at app startup) ----
def setup_tracing(
    service_name: str = "MOinfo",
):
    resource = Resource.create({
        "service.name": service_name
    })

    provider = TracerProvider(resource=resource)
    trace.set_tracer_provider(provider)

    otlp_exporter = OTLPSpanExporter(
        endpoint="http://localhost:4317",
        insecure=True
    )

    span_processor = BatchSpanProcessor(otlp_exporter)
    provider.add_span_processor(span_processor)


# ---- Get tracer (reuse everywhere) ----
def get_tracer(name: str = __name__):
    return trace.get_tracer(name)


# ---- Decorator for tracing functions ----
def traced(span_name: str = None):
    def decorator(func):
        tracer = get_tracer(func.__module__)

        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            name = span_name or func.__name__

            with tracer.start_as_current_span(name) as span:
                # Optional: add useful metadata
                span.set_attribute("function.name", func.__name__)
                span.set_attribute("module", func.__module__)

                guid = kwargs.get("guid")
                if guid is not None:
                    span.set_attribute("bill_id", str(guid))

                try:
                    result = func(*args, **kwargs)
                    return result
                except Exception as e:
                    span.record_exception(e)
                    span.set_status(
                        trace.status.Status(trace.status.StatusCode.ERROR)
                    )
                    raise

        return wrapper
    return decorator