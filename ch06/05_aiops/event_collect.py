"""여러 곳에 흩어진 장애 이벤트를 하나의 형식으로 모으는 모듈."""
import json
import re
from datetime import datetime
from pathlib import Path
import pandas as pd

EVENT_DIR = Path("events")
LOG_PATTERN = re.compile(
    r"^(?P<ts>[\d-]{10} [\d:]{8}) (?P<level>ERROR|WARN)\s+"
    r"(?P<path>\S+) took=(?P<took>\d+)ms")
def make_event(source, ts, kind, target, value, message):
    """어디서 왔든 똑같은 모양의 사전으로 만든다."""
    return {"event_id": f"{source}-{ts:%Y%m%d%H%M%S}-{kind}",
            "occurred_at": ts.isoformat(timespec="seconds"),
            "source": source, "kind": kind, "target": target,
            "value": round(float(value), 2), "message": message}
def from_metrics(path, cpu_limit=70.0, mem_limit=85.0):
    """메트릭 CSV 에서 임계치를 넘은 시점을 이벤트로 바꾼다."""
    df = pd.read_csv(path, parse_dates=["ts"])
    events = []
    for col, kind, limit in (("cpu", "cpu_high", cpu_limit),
                             ("mem", "mem_high", mem_limit)):
        for _, row in df[df[col] >= limit].iterrows():
            events.append(make_event( "metric", row["ts"], kind, "ai-app-01",
                row[col], f"{col} 사용률 {row[col]:.1f}%"))
    return events
def from_log(path, slow_ms=1000):         # 로그 파일에서 오류와 느린 응답을 이벤트로 바꾼다.
    events = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        m = LOG_PATTERN.match(line)
        if not m:                  # 형식이 다른 줄은 그냥 넘긴다
            continue
        ts = datetime.strptime(m["ts"], "%Y-%m-%d %H:%M:%S")
        took = int(m["took"])
        if m["level"] == "ERROR":
            events.append(make_event("log", ts, "app_error", m["path"], took,
                                     "업스트림 연결 실패"))
        elif took >= slow_ms:
            events.append(make_event("log", ts, "slow_response",
                                     m["path"], took, f"응답에 {took}ms 가 걸렸다"))
    return events
def save(events):                         # 시각 순서로 정렬해 JSON Lines 형식으로 저장한다.
    EVENT_DIR.mkdir(exist_ok=True)
    path = EVENT_DIR / "events.jsonl"
    lines = [json.dumps(e, ensure_ascii=False) for e
             in sorted(events, key=lambda x: x["occurred_at"])]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path
if __name__ == "__main__":
    got = from_metrics("data/metrics.csv") + from_log("data/app.log")
    print(f"수집 이벤트 : {len(got)}건  →  {save(got)}")
    print(pd.Series([e["kind"] for e in got])
          .value_counts().to_string())
    print(json.dumps(min(got, key=lambda x: x["occurred_at"]),
                     ensure_ascii=False, indent=2))
