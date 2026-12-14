"""Trace와 Span을 손으로 만들어 보며 구조를 익힌다 (라이브러리 없이)."""
import random
RNG = random.Random(2026)   # 교재와 같은 값이 나오도록 씨앗을 고정한다
                            # 실제 서비스에서는 secrets.token_hex 를 쓴다

def new_trace_id():
    """Trace ID — 16바이트(32자리 16진수). 요청 하나에 하나만."""
    return RNG.randbytes(16).hex()

def new_span_id():
    """Span ID — 8바이트(16자리 16진수). 구간마다 새로."""
    return RNG.randbytes(8).hex()

class Span:
    """작업 한 토막. 이름·시작·길이·부모를 가진다."""

    def __init__(self, name, start_ms, duration_ms, trace_id, parent=None):
        self.name = name
        self.start = start_ms              # Trace 시작으로부터 몇 ms 뒤인가
        self.duration = duration_ms        # 몇 ms 걸렸는가
        self.trace_id = trace_id           # 같은 요청이면 모두 같다
        self.span_id = new_span_id()       # 이 구간만의 번호
        self.parent_id = parent.span_id if parent else None
        self.attrs = {}                    # 부가 정보(속성)

    def set(self, **kw):
        """속성을 붙인다 — 모델 이름, 토큰 수 같은 것."""
        self.attrs.update(kw)
        return self

# ── 하나의 요청을 Span 일곱 개로 표현한다 ───────────────────
tid = "a1b2c3d4e5f60718" * 2               # 설명을 위해 고정값을 쓴다
root = Span("POST /v1/chat", 0, 4820, tid).set(service="ai-gateway")
auth = Span("auth.verify_token", 10, 18, tid, root).set(service="ai-auth")
search = Span("vector.search", 40, 640, tid, root).set(service="vector-db")
gen = Span("model.generate", 690, 4050, tid, root).set(model="llm-7b")
load = Span("gpu.load_weights", 700, 3100, tid, gen).set(service="gpu-worker")
dec = Span("gpu.decode", 3820, 910, tid, gen).set(tokens=256)
build = Span("response.build", 4740, 80, tid, root)
SPANS = [root, auth, search, gen, load, dec, build]

if __name__ == "__main__":                 # 직접 실행할 때만 표를 찍는다
    print("Trace ID :", tid)
    print("%-20s %-18s %-18s %7s %7s"
          % ("이름", "span_id", "parent_id", "시작", "길이"))
    print("-" * 76)
    for s in SPANS:
        print("%-20s %-18s %-18s %5dms %5dms"
              % (s.name, s.span_id, s.parent_id or "(root)", s.start, s.duration))
