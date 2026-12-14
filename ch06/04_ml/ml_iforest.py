"""Isolation Forest 로 이상치를 찾아내는 프로그램."""
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest

SEED = 20260401
FEATURES = ["cpu", "mem", "resp_ms"]
df = pd.read_csv("data/metrics.csv", parse_dates=["ts"]).set_index("ts")
X = df[FEATURES].to_numpy()
print(f"입력 모양 : {X.shape}  (행 {X.shape[0]}, 특성 {X.shape[1]})")

# ① 모델을 만든다 — contamination 은 이상치의 예상 비율
model = IsolationForest(n_estimators=200, max_samples=256,
                        contamination=0.03, random_state=SEED)

# ② 학습 — 정답을 주지 않는 비지도 학습이다
model.fit(X)
print(f"나무 개수 : {len(model.estimators_)}개")

# ③ 판정 — -1 이 이상, 1 이 정상이다
df["if_pred"] = np.where(model.predict(X) == -1, 1, 0)
df["if_score"] = -model.score_samples(X)   # 클수록 이상에 가깝다

# ④ 정답과 맞춰 본다
hit = int(((df["if_pred"] == 1) & (df["label"] == 1)).sum())
fa = int(((df["if_pred"] == 1) & (df["label"] == 0)).sum())
total = int((df["label"] == 1).sum())
print(f"\n이상 판정 {int(df['if_pred'].sum())}개  "
      f"맞춤 {hit}/{total}  헛경보 {fa}  "
      f"재현율 {hit / total * 100:.1f}%")
print("\n[이상 점수 상위 3개]")
print(df.nlargest(3, "if_score")[FEATURES + ["if_score", "label"]]
        .round(3).to_string())

# ⑤ contamination 을 바꾸면 자르는 지점만 옮겨진다
print("\n[contamination 값 비교]")
for c in (0.01, 0.03, 0.05):
    flag = IsolationForest(n_estimators=200, contamination=c,
                           random_state=SEED).fit_predict(X) == -1
    h = int((flag & (df["label"] == 1).to_numpy()).sum())
    f = int((flag & (df["label"] == 0).to_numpy()).sum())
    print(f"  c={c:<5} 판정 {int(flag.sum()):>3}  "
          f"맞춤 {h:>2}  헛경보 {f:>3}")

df[["label", "if_pred", "if_score"]].to_csv(
    "data/detect_iforest.csv", encoding="utf-8")
print("\n저장 완료 : data/detect_iforest.csv")
