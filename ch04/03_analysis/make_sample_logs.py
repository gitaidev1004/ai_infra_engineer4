"""실습용 샘플 로그 세 가지를 만든다 — 접근 · 추론 · 커널 로그."""
import json
import random
from datetime import datetime, timedelta
from pathlib import Path
OUT = Path("logs")                       # 만들어진 파일이 들어갈 폴더
OUT.mkdir(exist_ok=True)
random.seed(42)                          # 매번 같은 결과가 나오게 고정한다
BASE = datetime(2026, 3, 11, 9, 12, 0)   # 장애가 난 시각을 기준으로 삼는다
ROUTES = ["/v1/chat"] * 6 + ["/v1/embed"] * 2 + ["/healthz"]

def access_lines():
    """Nginx 접근 로그 모양의 줄을 만든다."""
    out = []
    for i in range(120):
        t = BASE + timedelta(seconds=i * 0.5)
        route = random.choice(ROUTES)
        # 36~48초 구간의 /v1/chat 요청만 80% 확률로 실패시킨다
        bad = 36 <= (t - BASE).total_seconds() <= 48 and route == "/v1/chat"
        status = 500 if (bad and random.random() < 0.8) else 200
        ms = random.randint(4000, 5200) if status == 500 else random.randint(120, 900)
        out.append('10.0.1.%d - - [%s] "POST %s HTTP/1.1" %d %d %d'
                   % (20 + i % 8, t.strftime("%d/%b/%Y:%H:%M:%S +0900"),
                      route, status, random.randint(100, 2000), ms))
    return out

def infer_lines():
    """AI 추론 로그를 JSON Lines 형식으로 만든다."""
    out = []
    for i in range(80):
        t = BASE + timedelta(seconds=i * 0.75)
        slow = 38 <= (t - BASE).total_seconds() <= 47
        bad = slow and i % 3 == 0
        rec = {"ts": t.isoformat(timespec="milliseconds"),
               "level": "ERROR" if bad else "INFO",
               "logger": "ai.infer",
               "trace_id": "a1b2c3d4e5f6071%d" % (i % 10),
               "model": "llm-7b",
               "input_tokens": random.randint(60, 400),
               "output_tokens": random.randint(20, 300),
               "latency_ms": random.randint(3800, 5200) if slow
                             else random.randint(200, 1400),
               "gpu_mem_mb": random.randint(21000, 23500) if slow
                             else random.randint(9000, 15000),
               "msg": "추론 실패 - CUDA out of memory" if bad else "추론 완료"}
        out.append(json.dumps(rec, ensure_ascii=False))
    return out

def kernel_lines():
    """GPU 드라이버가 커널 로그에 남기는 줄을 흉내 낸다."""
    return [
        "2026-03-11T09:10:02 kernel: NVRM: loading NVIDIA Kernel Module 550.90",
        "2026-03-11T09:12:31 kernel: NVRM: Xid (PCI:0000:17:00): 63, Row Remapper",
        "2026-03-11T09:12:34 kernel: NVRM: Xid (PCI:0000:17:00): 48, Double Bit ECC",
        "2026-03-11T09:12:41 kernel: Out of memory: Killed process 2871 (python)",
        "2026-03-11T09:12:48 kernel: NVRM: GPU 0000:17:00 has fallen off the bus",
        "2026-03-11T09:13:30 kernel: NVRM: GPU 0000:17:00.0 reset successful"]
for name, lines in [("access.log", access_lines()),
                    ("infer.jsonl", infer_lines()),
                    ("kernel.log", kernel_lines())]:
    (OUT / name).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("%-14s %4d줄 생성" % (name, len(lines)))
print("샘플 로그 준비 완료 ->", OUT.resolve())
