"""시계열 메트릭을 결측·중복·단위까지 정리하는 전처리 프로그램."""
import numpy as np
import pandas as pd
rng = np.random.default_rng(20260401)
# ① 원본을 읽고 시각을 색인으로 올린다
df = pd.read_csv("data/metrics.csv", parse_dates=["ts"]).set_index("ts")
print(f"원본        : {len(df)}행")
# ② 일부러 결측과 중복을 만들어 전처리를 연습한다
hole = rng.choice(len(df), 60, replace=False)
dirty = df.copy()
dirty.iloc[hole, dirty.columns.get_loc("cpu")] = np.nan
dirty = pd.concat([dirty, dirty.iloc[:5]])   # 같은 시각 5행 중복
print(f"흠집 추가   : {len(dirty)}행  "
      f"결측 {int(dirty['cpu'].isna().sum())}개")
# ③ 중복 제거 — 같은 시각은 마지막 값만 남긴다
clean = dirty[~dirty.index.duplicated(keep="last")].sort_index()
print(f"중복 제거   : {len(clean)}행")
# ④ 결측 보간 — 앞뒤 값을 직선으로 이어 메운다
clean["cpu"] = clean["cpu"].interpolate(method="time", limit=5)
clean["cpu"] = clean["cpu"].ffill().bfill()
print(f"보간 후 결측: {int(clean['cpu'].isna().sum())}개")
# ⑤ 리샘플링 — 1분 값을 5분 평균으로 줄인다
five = clean.resample("5min").agg( {"cpu": "mean", "mem": "mean",
     "resp_ms": "max", "label": "max"})
print(f"5분 평균    : {len(five)}행")
# ⑥ 이동평균·표준편차(창 20분)와 0~1 정규화
roll = clean["cpu"].rolling(window=20, min_periods=1)
clean["ma20"] = roll.mean()
clean["sd20"] = roll.std().fillna(0)
lo, hi = clean["cpu"].min(), clean["cpu"].max()
clean["cpu_norm"] = (clean["cpu"] - lo) / (hi - lo)
clean.to_csv("data/metrics_clean.csv", encoding="utf-8")
print("\n[전처리 결과 앞 3행]")
cols = ["cpu", "ma20", "sd20", "cpu_norm"]
print(clean[cols].head(3).round(3).to_string())
