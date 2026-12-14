"""CPU 와 메모리를 함께 보고 이상을 판정하는 통합 탐지 모듈."""
import pandas as pd

RULES = {"cpu": {"warn": 50.0, "crit": 70.0},
         "mem": {"warn": 75.0, "crit": 85.0}}
Z_LIMIT, HOLD = 3.0, 3

def zscore(s):                            # 수정 Z-Score — 이상값에 덜 흔들리는 방식이다.
    med = s.median()
    return 0.6745 * (s - med) / (s - med).abs().median()

def rule_grade(v, rule):                  # 임계치 규칙으로 0·1·2점을 매긴다.
    return 2 if v >= rule["crit"] else (1 if v >= rule["warn"] else 0)

def detect(df):                           # 규칙 점수와 통계 점수를 더해 최종 등급을 만든다.
    out = pd.DataFrame(index=df.index)
    for name in ("cpu", "mem"):
        out[f"{name}_rule"] = df[name].apply(rule_grade, rule=RULES[name])
        out[f"{name}_z"] = zscore(df[name])
    out["score"] = (out["cpu_rule"] + out["mem_rule"]
                    + (out["cpu_z"].abs() >= Z_LIMIT).astype(int) * 2
                    + (out["mem_z"].abs() >= Z_LIMIT).astype(int))
    out["level"] = pd.cut(out["score"], [-1, 0, 2, 4, 99],
                          labels=["OK", "NOTICE", "WARN", "CRIT"])
    fire = out["score"] >= 3
    run = fire.astype(int).groupby( (fire != fire.shift()).cumsum()).cumsum()
    out["fire"] = run >= HOLD
    return out

if __name__ == "__main__":
    df = pd.read_csv("data/metrics.csv", parse_dates=["ts"]).set_index("ts")
    res = detect(df)
    print("[등급별 개수]")
    print(res["level"].value_counts()
          .reindex(["OK", "NOTICE", "WARN", "CRIT"]).to_string())
    hit = int((res["fire"] & (df["label"] == 1)).sum())
    fa = int((res["fire"] & (df["label"] == 0)).sum())
    total = int((df["label"] == 1).sum())
    print(f"\n경보 {int(res['fire'].sum())}  맞춤 {hit}  "
          f"헛경보 {fa}  재현율 {hit / total * 100:.1f}%")
    print("\n[점수 상위 3개]")
    top = res.nlargest(3, "score")[["cpu_rule", "mem_rule", "score", "level"]]
    print(top.join(df[["cpu", "mem"]]).round(1).to_string())
    res.to_csv("data/detect_rule.csv", encoding="utf-8")
    print("\n저장 완료 : data/detect_rule.csv")
