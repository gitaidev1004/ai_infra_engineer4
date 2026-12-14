"""Jaeger API에서 받은 Trace 목록(JSON)을 읽어 성능 보고서를 만든다."""
import json
import statistics
from collections import defaultdict
from pathlib import Path
payload = json.loads(Path("traces.json").read_text(encoding="utf-8"))
traces = payload["data"]          # Jaeger는 결과를 data 배열에 담아 준다
print("불러온 Trace 수 :", len(traces))
durations = []                    # Trace 전체 길이(ms) 모음
self_times = defaultdict(list)    # 작업 이름별 '자기 시간' 모음
errors = 0

def parent_of(span):
    """Jaeger는 부모를 references 배열의 CHILD_OF 로 표시한다."""
    for ref in span.get("references", []):
        if ref["refType"] == "CHILD_OF":
            return ref["spanID"]
    return None
for tr in traces:
    spans = tr["spans"]
    child_sum = defaultdict(int)          # 자식들이 쓴 시간을 부모별로 더한다
    for s in spans:
        p = parent_of(s)
        if p:
            child_sum[p] += s["duration"]
    root = next(s for s in spans if parent_of(s) is None)
    durations.append(root["duration"] / 1000.0)   # 마이크로초 -> 밀리초
    for s in spans:
        own = (s["duration"] - child_sum[s["spanID"]]) / 1000.0
        self_times[s["operationName"]].append(max(0.0, own))
        errors += sum(1 for t in s.get("tags", [])
                      if t["key"] == "error" and t["value"] is True)

def pct(values, p):
    s = sorted(values)
    return s[min(len(s) - 1, int(len(s) * p / 100))]
print("\n[요청 전체 응답 시간 (ms)]")
print("  평균 %.1f / p50 %.1f / p95 %.1f / 최대 %.1f"
      % (statistics.mean(durations), pct(durations, 50),
         pct(durations, 95), max(durations)))
print("  오류 표시가 붙은 Span %d개" % errors)
print("\n[작업별 '자기 시간' — 그 구간이 스스로 쓴 시간]")
print("  %-20s %5s %8s %8s %9s" % ("작업 이름", "건수", "평균ms", "p95ms", "총합ms"))
print("  " + "-" * 56)
rows = [(statistics.mean(v), k, v) for k, v in self_times.items()]
for avg, name, v in sorted(rows, reverse=True):
    print("  %-20s %5d %8.1f %8.1f %9.1f"
          % (name, len(v), avg, pct(v, 95), sum(v)))
top = max(rows)
print("\n개선 우선순위 1위 : %s" % top[1])
print("  전체 응답 시간의 %.0f%% 를 차지한다. 절반으로 줄이면"
      % (sum(top[2]) / sum(durations) * 100))
print("  평균이 %.0fms -> %.0fms 가 된다."
      % (statistics.mean(durations), statistics.mean(durations) - top[0] / 2))
