"""Z-Score 와 수정 Z-Score 로 이상 점수를 계산하는 프로그램."""
import pandas as pd

Z_LIMIT = 3.0       # 이 값을 넘으면 이상으로 본다
df = pd.read_csv("data/metrics.csv", parse_dates=["ts"]).set_index("ts")
cpu = df["cpu"]

# ① 일반 Z-Score — (값 - 평균) ÷ 표준편차
mu, sd = cpu.mean(), cpu.std()
df["z"] = (cpu - mu) / sd

# ② 수정 Z-Score — 중앙값과 MAD 를 써서 이상값에 덜 흔들린다
med = cpu.median()
mad = (cpu - med).abs().median()
df["mz"] = 0.6745 * (cpu - med) / mad
print(f"평균 {mu:.2f} 표준편차 {sd:.2f} / "
      f"중앙값 {med:.2f} MAD {mad:.2f}")

print("\n[Z-Score 상위 3개]")
print(df.nlargest(3, "z")[["cpu", "z", "mz", "label"]]
        .round(2).to_string())

# ③ 임계선을 넘긴 개수와 성적
total = int((df["label"] == 1).sum())
for name, col in (("Z-Score", "z"), ("수정 Z", "mz")):
    flag = df[col].abs() >= Z_LIMIT
    hit = int((flag & (df["label"] == 1)).sum())
    fa = int((flag & (df["label"] == 0)).sum())
    print(f"\n{name} |점수|>={Z_LIMIT} : 판정 {int(flag.sum()):>3}  "
          f"맞춤 {hit:>2}  헛경보 {fa:>2}  "
          f"재현율 {hit / total * 100:5.1f}%")

# ④ 이동 Z-Score — 최근 60분만 기준으로 삼는다
base = cpu.shift(1).rolling(60, min_periods=20)
df["rz"] = (cpu - base.mean()) / base.std()
print(f"\n이동 Z-Score 판정 "
      f"{int((df['rz'].abs() >= Z_LIMIT).sum())}개  "
      f"최댓값 {df['rz'].max():.2f}")
