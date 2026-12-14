# ── ⑤ LLM 전용 메트릭 ──────────────────────────────────────
PROMPT_TOKENS = Counter(
    "ai_prompt_tokens",
    "입력으로 받은 누적 토큰 수",
    ["model"],
)

TTFT = Histogram(
    "ai_time_to_first_token_seconds",
    "첫 토큰이 나오기까지 걸린 시간(초)",
    ["model"],
    buckets=(0.1, 0.2, 0.5, 1.0, 2.0, 5.0),
)

MODEL_LOADED = Gauge(
    "ai_model_loaded",
    "모델이 메모리에 올라와 있으면 1, 아니면 0",
    ["model"],
)

# 서비스가 시작될 때 모델이 올라왔다고 표시한다
MODEL_LOADED.labels(model="demo-llm-7b").set(1)
