"""Matplotlib 으로 운영 메트릭을 그림 파일로 그려 내는 프로그램."""
import matplotlib
matplotlib.use("Agg")        # 창을 띄우지 않고 파일로만 저장
import matplotlib.pyplot as plt
import pandas as pd
plt.rcParams["font.family"] = "Malgun Gothic"
plt.rcParams["axes.unicode_minus"] = False
df = pd.read_csv("data/metrics_clean.csv", parse_dates=["ts"]).set_index("ts")
# 위아래 두 칸으로 나누고 시간 축을 함께 쓴다
fig, ax = plt.subplots(2, 1, figsize=(10, 6), sharex=True)
# ① 위 그림 — CPU 원본과 20분 이동평균, 임계선
ax[0].plot(df.index, df["cpu"], lw=0.6, color="#9aa5b4",
           label="CPU raw")
ax[0].plot(df.index, df["ma20"], lw=1.6, color="#1d4ea0",
           label="CPU MA20")
ax[0].axhline(60, ls="--", lw=1.0, color="#c65a14",
              label="threshold 60%")
ax[0].set_ylabel("CPU (%)")
ax[0].legend(loc="upper left", fontsize=8)
ax[0].grid(alpha=0.3)
# ② 아래 그림 — 응답 시간, 이상 구간은 붉게 표시
normal = df[df["label"] == 0]
bad = df[df["label"] == 1]
ax[1].scatter(normal.index, normal["resp_ms"], s=3,
              color="#7f8c9b", label="normal")
ax[1].scatter(bad.index, bad["resp_ms"], s=12,
              color="#c0392b", label="anomaly")
ax[1].set_ylabel("resp (ms)")
ax[1].legend(loc="upper left", fontsize=8)
ax[1].grid(alpha=0.3)
fig.suptitle("Operation metrics 2026-04-01", fontsize=11)
fig.tight_layout()
fig.savefig("data/metrics_plot.png", dpi=120)
print("저장 완료 : data/metrics_plot.png")
print(f"이상 점 개수 : {len(bad)}개 / 전체 {len(df)}개")
