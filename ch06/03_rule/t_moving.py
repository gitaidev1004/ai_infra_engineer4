"""이동평균으로 추세를 뽑고 실제 값과의 차이를 보는 프로그램."""
import pandas as pd

df = pd.read_csv("data/metrics.csv", parse_dates=["ts"]).set_index("ts")
cpu = df["cpu"]

# ① 단순이동평균(SMA) — 창 안의 값을 똑같은 무게로 평균
df["sma10"] = cpu.rolling(window=10, min_periods=1).mean()
df["sma60"] = cpu.rolling(window=60, min_periods=1).mean()

# ② 지수이동평균(EMA) — 최근 값에 더 큰 무게
df["ema10"] = cpu.ewm(span=10, adjust=False).mean()

# ③ 잔차 — 실제 값에서 이동평균을 뺀 나머지
df["resid"] = cpu - df["sma10"]

print("[07:00 급등 전후]")
cols = ["cpu", "sma10", "sma60", "ema10", "resid"]
print(df.loc["2026-04-01 06:59":"2026-04-01 07:03", cols]
        .round(2).to_string())

# ④ 창 길이가 길수록 매끄럽지만 봉우리가 깎인다
for w in (5, 10, 60):
    sma = cpu.rolling(window=w, min_periods=1).mean()
    print(f"  창 {w:>2}분 : 표준편차 {sma.std():5.2f}  "
          f"최댓값 {sma.max():5.1f}%")
