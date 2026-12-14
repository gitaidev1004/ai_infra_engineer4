"""실습용 애플리케이션 로그를 시드를 고정해 생성하는 프로그램."""
import numpy as np
import pandas as pd
SEED, LINES = 20260401, 8000
rng = np.random.default_rng(SEED)
LEVELS = ["INFO", "WARN", "ERROR"]
WEIGHT = [0.90, 0.07, 0.03]          # 레벨이 나올 확률
PATHS = ["/api/predict", "/api/health", "/api/upload", "/api/login"]
MSG = {"INFO": "request completed", "WARN": "slow response detected",
       "ERROR": "upstream connection failed"}
# ① 줄 사이 간격을 1~20초로 두고 시각을 쌓아 간다
start = pd.Timestamp("2026-04-01 00:00:00")
gaps = rng.integers(1, 20, LINES)
stamps = start + pd.to_timedelta(np.cumsum(gaps), unit="s")
# ② 레벨·경로·걸린 시간을 확률에 따라 뽑는다
levels = rng.choice(LEVELS, LINES, p=WEIGHT)
paths = rng.choice(PATHS, LINES)
took = rng.integers(8, 420, LINES)
took = np.where(levels == "WARN", took + 900, took)
# ③ 한 줄씩 글자로 만들어 파일에 쓴다
with open("data/app.log", "w", encoding="utf-8") as fp:
    for t, lv, pa, ms in zip(stamps, levels, paths, took):
        fp.write(f"{t:%Y-%m-%d %H:%M:%S} {lv:<5} {pa} "
                 f"took={ms}ms {MSG[lv]}\n")
print(f"생성 완료 : data/app.log  {LINES}줄")
for lv in LEVELS:
    print(f"  {lv:<5} {int((levels == lv).sum()):>5}줄")
