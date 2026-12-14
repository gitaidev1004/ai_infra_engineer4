@app.get("/healthz")
def healthz() -> dict:
    """살아 있는지 확인하는 주소."""
    return {"status": "ok"}


@app.post("/predict")
async def predict(payload: dict) -> dict:
    """추론을 흉내 내는 엔드포인트."""
    text = payload.get("text", "")

    # 실제 모델 호출 대신 0.05~0.8초를 무작위로 쉰다
    delay = random.uniform(0.05, 0.8)
    time.sleep(delay)

    # 20번에 한 번쯤 일부러 실패시켜 오류율을 관찰한다
    if random.random() < 0.05:
        raise RuntimeError("model backend unavailable")

    generated = max(1, len(text) // 2)
    TOKENS.labels(model="demo-llm-7b").inc(generated)

    return {
        "model": "demo-llm-7b",
        "tokens": generated,
        "latency_seconds": round(delay, 3),
    }
