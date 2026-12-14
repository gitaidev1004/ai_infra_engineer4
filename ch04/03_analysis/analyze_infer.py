"""AI 추론 로그(JSON Lines)의 지연 시간과 GPU 메모리를 통계로 정리한다."""
import json
import statistics
from pathlib import Path
LOG = Path("logs/infer.jsonl")

# 한 줄이 곧 하나의 JSON이므로 줄마다 json.loads 를 부른다
records = [json.loads(ln) for ln in
           LOG.read_text(encoding="utf-8").splitlines() if ln.strip()]
ok = [r for r in records if r["level"] == "INFO"]
ng = [r for r in records if r["level"] == "ERROR"]

def pct(values, p):
    """백분위수 — 정렬한 뒤 p% 지점의 값을 고른다."""
    s = sorted(values)
    return s[min(len(s) - 1, int(len(s) * p / 100))]
lat = [r["latency_ms"] for r in records]
print("전체 추론 건수 :", len(records))
print("  성공 %d건 / 실패 %d건 (실패율 %.1f%%)"
      % (len(ok), len(ng), len(ng) * 100 / len(records)))
print("\n[응답 시간 분포 (ms)]")
print("  평균 %7.1f / 중앙값 %5d / p90 %5d / p95 %5d / 최대 %5d"
      % (statistics.mean(lat), pct(lat, 50), pct(lat, 90),
         pct(lat, 95), max(lat)))
print("\n[GPU 메모리 사용량 (MB)]")
print("  성공 요청 평균 %7.0f" % statistics.mean([r["gpu_mem_mb"] for r in ok]))
print("  실패 요청 평균 %7.0f" % statistics.mean([r["gpu_mem_mb"] for r in ng]))
print("\n[실패한 요청의 trace_id]")
for r in ng:
    print("  %s  %s  %5dms  %s"
          % (r["ts"][11:19], r["trace_id"], r["latency_ms"], r["msg"]))
speed = sorted((r["output_tokens"] * 1000 / r["latency_ms"], r["ts"][11:19])
               for r in ok)
print("\n[초당 토큰 생성 속도]")
print("  가장 느림 %6.1f tok/s (%s) / 가장 빠름 %6.1f tok/s (%s)"
      % (speed[0] + speed[-1]))
