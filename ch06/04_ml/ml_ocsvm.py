"""One-Class SVM 으로 정상 영역의 경계를 배우는 프로그램."""
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.svm import OneClassSVM

FEATURES = ["cpu", "mem", "resp_ms"]
df = pd.read_csv("data/metrics.csv", parse_dates=["ts"]).set_index("ts")

# ① 표준화 — SVM 은 단위가 다르면 큰 수가 전부 지배한다
X = StandardScaler().fit_transform(df[FEATURES].to_numpy())
print(f"표준화 후 평균 {X.mean():.6f}  표준편차 {X.std():.4f}")

# ② 정상만 모아 학습한다 — 정상의 모양을 외우는 방식이다
train = X[df["label"].to_numpy() == 0]
model = OneClassSVM(kernel="rbf", nu=0.02, gamma="scale").fit(train)
print(f"학습 자료 {train.shape[0]}행 / "
      f"지지 벡터 {len(model.support_)}개")

# ③ 전체에 적용 — -1 이 경계 밖, 즉 이상이다
df["svm_pred"] = np.where(model.predict(X) == -1, 1, 0)
df["svm_score"] = -model.decision_function(X)
hit = int(((df["svm_pred"] == 1) & (df["label"] == 1)).sum())
fa = int(((df["svm_pred"] == 1) & (df["label"] == 0)).sum())
total = int((df["label"] == 1).sum())
print(f"\n이상 판정 {int(df['svm_pred'].sum())}  "
      f"맞춤 {hit}/{total}  헛경보 {fa}  "
      f"재현율 {hit / total * 100:.1f}%")

df[["label", "svm_pred", "svm_score"]].to_csv(
    "data/detect_ocsvm.csv", encoding="utf-8")
print("\n저장 완료 : data/detect_ocsvm.csv")
