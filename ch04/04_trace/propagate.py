"""서비스 사이로 Trace ID가 전달되는 모습을 traceparent 헤더로 확인한다."""
import random
RNG = random.Random(7)

def new_id(nbytes):
    return RNG.randbytes(nbytes).hex()

def make_traceparent(trace_id, span_id, sampled=True):
    """W3C 규격 : 버전-trace_id(32자리)-span_id(16자리)-플래그(2자리)"""
    return "00-%s-%s-%02x" % (trace_id, span_id, 1 if sampled else 0)

def parse_traceparent(value):
    """받은 헤더를 네 조각으로 나눈다."""
    ver, trace_id, span_id, flags = value.split("-")
    return {"version": ver, "trace_id": trace_id,
            "parent_span_id": span_id, "sampled": flags == "01"}
trace_id = new_id(16)       # 맨 앞 서비스에서 한 번만 만든다
header = None
for i, service in enumerate(["ai-gateway", "ai-infer", "gpu-worker"]):
    incoming = parse_traceparent(header) if header else None
    parent = incoming["parent_span_id"] if incoming else None
    span_id = new_id(8)     # 서비스마다 Span ID는 새로 만든다
    print("[%d] %s" % (i + 1, service))
    print("    받은 헤더 :", header or "(없음 — 여기가 출발점이다)")
    print("    trace_id  :", trace_id, "<- 끝까지 바뀌지 않는다")
    print("    span_id   :", span_id, "<- 새로 만든다")
    print("    parent_id :", parent or "(없음 = Root Span)")
    header = make_traceparent(trace_id, span_id)
    if i < 2:
        print("    보낼 헤더 :", header)
    print()
print("세 서비스의 Span은 trace_id 가 같으므로")
print("Jaeger가 나중에 하나의 Trace로 조립할 수 있다.")
