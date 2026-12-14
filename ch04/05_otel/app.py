"""OpenTelemetry로 계측한 AI 추론 API — FastAPI 예제."""
import logging
import random
import time
from fastapi import FastAPI
from pydantic import BaseModel
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

# ── ① 이 서비스가 누구인지 밝힌다 ─────────────────────────
resource = Resource.create({"service.name": "ai-infer",      # Jaeger에 뜨는 이름
                            "service.version": "1.0.0",
                            "deployment.environment": "dev"})

# ── ② Tracer를 준비하고 내보낼 곳을 정한다 ────────────────
provider = TracerProvider(resource=resource)
exporter = OTLPSpanExporter(endpoint="http://localhost:4318/v1/traces")
provider.add_span_processor(BatchSpanProcessor(exporter))
trace.set_tracer_provider(provider)
tracer = trace.get_tracer(__name__)
logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(name)s %(message)s")
log = logging.getLogger("ai.infer")
app = FastAPI(title="AI 추론 API")
FastAPIInstrumentor.instrument_app(app)   # ③ 요청마다 Span이 자동으로 생긴다

class ChatRequest(BaseModel):
    prompt: str
    top_k: int = 5

def current_trace_id() -> str:
    """지금 처리 중인 요청의 Trace ID를 16진수 문자열로 돌려준다."""
    ctx = trace.get_current_span().get_span_context()
    return format(ctx.trace_id, "032x")

@app.post("/v1/chat")
def chat(req: ChatRequest):
    tid = current_trace_id()
    with tracer.start_as_current_span("vector.search") as span:   # 수동 Span ①
        span.set_attribute("search.top_k", req.top_k)
        time.sleep(random.uniform(0.05, 0.3))
        docs = ["doc-%d" % i for i in range(req.top_k)]
        span.set_attribute("search.hit_count", len(docs))
    with tracer.start_as_current_span("model.generate") as span:  # 수동 Span ②
        span.set_attribute("model.name", "llm-7b")
        span.set_attribute("model.input_tokens", len(req.prompt))
        time.sleep(random.uniform(0.3, 1.2))
        out_tokens = random.randint(40, 300)
        span.set_attribute("model.output_tokens", out_tokens)
        span.add_event("generation.finished", {"tokens": out_tokens})

    # 로그에 Trace ID를 남겨야 로그와 추적을 이어 볼 수 있다
    log.info("추론 완료 trace_id=%s tokens=%d", tid, out_tokens)
    return {"trace_id": tid, "docs": docs, "output_tokens": out_tokens}

@app.get("/healthz")
def healthz():
    return {"status": "ok"}
