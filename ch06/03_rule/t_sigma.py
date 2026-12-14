"""표준편차 밴드(3시그마)로 이상을 가려내는 프로그램."""
import pandas as pd

WINDOW, K = 60, 3.0      # 창 길이(분), 밴드 폭 배수
df = pd.read_csv("data/metrics.csv", parse_dates=["ts"]).set_index("ts")
cpu = df["cpu"]

# ① 창을 한 칸 밀어 둔다 — 지금 값이 자기 기준에 섞이면 안 된다
base = cpu.shift(1).rolling(window=WINDOW, min_periods=20)
mu, sd = base.mean(), base.std()
df["upper"] = mu + K * sd
df["lower"] = (mu - K * sd).clip(lower=0)
df["out"] = (cpu > df["upper"]) | (cpu < df["lower"])

# ② 전체 자료로 한 번만 구한 고정 기준과 비교한다
g_mu, g_sd = cpu.mean(), cpu.std()
fixed = cpu > g_mu + K * g_sd
print(f"이동 밴드 이탈 {int(df['out'].sum())}개 / "
      f"고정 기준 이탈 {int(fixed.sum())}개")

# ③ 정답(label)과 맞춰 본다
total = int((df["label"] == 1).sum())
for name, flag in (("이동 밴드", df["out"]), ("고정 기준", fixed)):
    hit = int((flag & (df["label"] == 1)).sum())
    fa = int((flag & (df["label"] == 0)).sum())
    print(f"  {name} : 맞춤 {hit:>2}  헛경보 {fa:>2}  "
          f"재현율 {hit / total * 100:5.1f}%")

# ④ 밴드 폭 K 를 바꾸어 민감도를 본다
for k in (2.0, 3.0, 4.0):
    out = cpu > mu + k * sd
    hit = int((out & (df["label"] == 1)).sum())
    fa = int((out & (df["label"] == 0)).sum())
    print(f"  K={k:<4} 이탈 {int(out.sum()):>3}  "
          f"맞춤 {hit:>2}  헛경보 {fa:>3}")
