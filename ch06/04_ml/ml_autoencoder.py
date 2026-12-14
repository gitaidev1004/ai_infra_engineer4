"""NumPy 만으로 오토인코더를 만들어 복원 오차로 이상을 찾는다."""
import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler

SEED, HIDDEN, EPOCHS, LR = 20260401, 2, 400, 0.08
FEATURES = ["cpu", "mem", "resp_ms"]
rng = np.random.default_rng(SEED)
df = pd.read_csv("data/metrics.csv", parse_dates=["ts"]).set_index("ts")

# ① 0~1 로 눌러 담는다 — 시그모이드 출력과 범위를 맞춘다
X = MinMaxScaler().fit_transform(df[FEATURES].to_numpy())
train = X[df["label"].to_numpy() == 0]      # 정상만 외운다
print(f"학습 자료 {train.shape}  은닉층 {HIDDEN}개")

# ② 가중치 초기화 — 입력 3 → 은닉 2 → 출력 3
n_in = X.shape[1]
W1 = rng.normal(0, 0.5, (n_in, HIDDEN)); b1 = np.zeros(HIDDEN)
W2 = rng.normal(0, 0.5, (HIDDEN, n_in)); b2 = np.zeros(n_in)

def sigmoid(z):                           # 결과를 0과 1 사이로 눌러 구부리는 함수.
    return 1.0 / (1.0 + np.exp(-z))

# ③ 학습 — 입력을 그대로 되돌려 놓도록 가중치를 고친다
for epoch in range(1, EPOCHS + 1):
    h = sigmoid(train @ W1 + b1)        # 압축
    out = sigmoid(h @ W2 + b2)          # 복원
    err = out - train
    d2 = err * out * (1 - out)          # 출력층의 책임
    d1 = (d2 @ W2.T) * h * (1 - h)      # 은닉층의 책임
    n = len(train)
    W2 -= LR * (h.T @ d2) / n; b2 -= LR * d2.mean(axis=0)
    W1 -= LR * (train.T @ d1) / n; b1 -= LR * d1.mean(axis=0)
    if epoch % 100 == 0:
        print(f"  epoch {epoch:>4}  "
              f"복원 오차(MSE) {np.mean(err ** 2):.6f}")

# ④ 전체에 적용해 복원 오차를 이상 점수로 삼는다
recon = sigmoid(sigmoid(X @ W1 + b1) @ W2 + b2)
df["ae_score"] = np.mean((recon - X) ** 2, axis=1)

# ⑤ 임계치는 정상 자료 오차의 99 분위로 정한다
limit = float(np.percentile(df.loc[df["label"] == 0, "ae_score"], 99))
df["ae_pred"] = (df["ae_score"] > limit).astype(int)
hit = int(((df["ae_pred"] == 1) & (df["label"] == 1)).sum())
fa = int(((df["ae_pred"] == 1) & (df["label"] == 0)).sum())
total = int((df["label"] == 1).sum())
print(f"\n임계치 {limit:.6f} / 판정 {int(df['ae_pred'].sum())}  "
      f"맞춤 {hit}/{total}  헛경보 {fa}")
print("\n[정상·이상 평균 복원 오차]")
print(df.groupby("label")["ae_score"].agg(["count", "mean", "max"])
        .round(5).to_string())
df[["label", "ae_pred", "ae_score"]].to_csv("data/detect_ae.csv",
                                            encoding="utf-8")
print("\n저장 완료 : data/detect_ae.csv")
