"""네 가지 이상 탐지 방법의 성적을 한 표로 비교하는 프로그램."""
import pandas as pd
from sklearn.metrics import (confusion_matrix,
                             precision_recall_fscore_support, roc_auc_score)

def read(name):
    return pd.read_csv(f"data/{name}.csv", parse_dates=["ts"]).set_index("ts")

# ① 앞 절에서 저장한 판정 결과를 모두 불러온다
y = read("metrics")["label"]
rule, iso = read("detect_rule"), read("detect_iforest")
svm, ae = read("detect_ocsvm"), read("detect_ae")
preds = {"규칙+Z": rule["fire"].astype(int), "IForest": iso["if_pred"],
         "OCSVM": svm["svm_pred"], "오토인코더": ae["ae_pred"]}
scores = {"IForest": iso["if_score"], "OCSVM": svm["svm_score"],
          "오토인코더": ae["ae_score"]}

# ② 혼동 행렬 — 네 칸의 뜻을 먼저 확인한다
cm = confusion_matrix(y, preds["IForest"])
print("[IForest 혼동 행렬]")
print(f"  정상→정상(TN) {cm[0][0]:>5}   정상→이상(FP) {cm[0][1]:>3}")
print(f"  이상→정상(FN) {cm[1][0]:>5}   이상→이상(TP) {cm[1][1]:>3}")

# ③ 정밀도·재현율·F1 을 한 줄씩 계산한다
print("\n[방법별 성적]")
print(f"{'방법':<10}{'정밀도':>9}{'재현율':>9}{'F1':>8}{'헛경보':>8}")
for name, pred in preds.items():
    p, r, f1, _ = precision_recall_fscore_support(
        y, pred, average="binary", zero_division=0)
    fp = int(((pred == 1) & (y == 0)).sum())
    print(f"{name:<10}{p * 100:>8.1f}%{r * 100:>8.1f}%"
          f"{f1:>8.3f}{fp:>8}")

# ④ ROC-AUC — 임계치와 무관하게 모델 자체를 비교한다
print("\n[ROC-AUC]")
for name, score in scores.items():
    print(f"  {name:<10} {roc_auc_score(y, score):.4f}")
