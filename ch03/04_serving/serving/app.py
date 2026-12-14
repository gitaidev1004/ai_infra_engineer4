"""실습용 가짜 AI 모델 서빙 API."""
import random, time
from fastapi import FastAPI, Response
from prometheus_client import (
    Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST)

app = FastAPI(title="fake-llm-serving")

# 요청 수를 세는 카운터 (라벨: 방식·주소·상태코드)
REQUESTS = Counter("http_requests_total", "처리한 요청 수",
                   ["method", "endpoint", "status"])

# 응답시간 분포를 담는 히스토그램
LATENCY = Histogram("http_request_duration_seconds", "응답시간(초)",
                    ["endpoint"],
                    buckets=(0.05, 0.1, 0.25, 0.5, 1, 2.5, 5, 10))

# 지금 처리 중인 요청 수
INFLIGHT = Gauge("http_requests_inflight", "처리 중인 요청 수")

# LLM 추론 전용 지표
TTFT = Histogram("llm_time_to_first_token_seconds", "첫 토큰 지연(초)",
                 buckets=(0.1, 0.2, 0.3, 0.5, 1.0, 2.0))
TOKENS = Counter("llm_generated_tokens_total", "생성 토큰 수")
QUEUE = Gauge("llm_queue_length", "추론 대기 요청 수")


def _simulate(endpoint: str) -> int:
    """지연과 오류를 흉내 내고 상태 코드를 돌려준다."""
    INFLIGHT.inc()                       # 처리 시작
    start = time.time()
    try:
        time.sleep(min(random.lognormvariate(-1.8, 0.7), 3.0))
        QUEUE.set(random.randint(0, 8))
        roll = random.random()
        if roll < 0.02:                  # 100번에 2번 서버 오류
            return 500
        if roll < 0.06:
            return 400
        return 200
    finally:                             # 오류가 나도 반드시 기록
        LATENCY.labels(endpoint=endpoint).observe(time.time() - start)
        INFLIGHT.dec()


@app.get("/v1/chat")
def chat():
    status = _simulate("/v1/chat")
    TTFT.observe(random.lognormvariate(-1.3, 0.4))
    TOKENS.inc(random.randint(20, 400))
    REQUESTS.labels("GET", "/v1/chat", str(status)).inc()
    return Response(status_code=status)


@app.get("/metrics")
def metrics():
    """Prometheus 가 긁어 갈 메트릭을 내보낸다."""
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
