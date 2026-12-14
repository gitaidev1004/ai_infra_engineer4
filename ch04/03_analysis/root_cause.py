"""세 가지 로그를 시각으로 맞춰 장애의 원인 순서를 재구성한다."""
import json
import re
from pathlib import Path
LOGS = Path("logs")
EVENTS = []          # (시각, 출처, 요약) 세 쪽짜리 목록

# ① 접근 로그 — 500 이상만 뽑는다
AC = re.compile(r'\[(?P<ts>[^\]]+)\] "\S+ (?P<route>\S+) [^"]*" '
                r'(?P<st>\d{3}) \d+ (?P<ms>\d+)$')
for line in (LOGS / "access.log").read_text(encoding="utf-8").splitlines():
    m = AC.search(line)
    if m and int(m["st"]) >= 500:
        EVENTS.append((m["ts"].split(":", 1)[1][:8], "접근로그",
                       "%s %s %sms" % (m["st"], m["route"], m["ms"])))

# ② 추론 로그 — ERROR 레벨만 뽑는다
for line in (LOGS / "infer.jsonl").read_text(encoding="utf-8").splitlines():
    r = json.loads(line)
    if r["level"] == "ERROR":
        EVENTS.append((r["ts"][11:19], "추론로그",
                       "%s (GPU %dMB)" % (r["msg"], r["gpu_mem_mb"])))

# ③ 커널 로그 — Xid·OOM·버스 이탈만 뽑는다
for line in (LOGS / "kernel.log").read_text(encoding="utf-8").splitlines():
    if "Xid" in line or "Out of memory" in line or "fallen off" in line:
        ts, _, body = line.partition(" kernel: ")
        EVENTS.append((ts[11:19], "커널로그", body.strip()))
EVENTS.sort()                              # 시각 순으로 한 줄에 세운다
print("=" * 62)
print("  장애 타임라인 — 세 로그를 하나의 시간축에 합쳤다")
print("=" * 62)
prev = None
for ts, src, text in EVENTS:
    print("%s %s  [%s] %s" % ("  " if ts == prev else "──", ts, src, text[:40]))
    prev = ts
print("=" * 62)
print("가장 먼저 기록된 쪽 :")
first = {}
for ts, src, _ in EVENTS:
    first.setdefault(src, ts)
for src, ts in sorted(first.items(), key=lambda x: x[1]):
    print("   %s  %s" % (ts, src))
print("→ 커널이 먼저 울었다면 원인은 코드가 아니라 하드웨어 쪽이다.")
