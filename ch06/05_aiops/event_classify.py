"""모은 이벤트를 심각도와 원인으로 분류하고 묶어 주는 모듈."""
import json
from pathlib import Path
import pandas as pd

SEVERITY = {"cpu_high": "P2", "mem_high": "P2",
            "app_error": "P1", "slow_response": "P3"}
CAUSE = {"cpu_high": "자원 포화", "mem_high": "자원 포화",
         "app_error": "의존 서비스 장애", "slow_response": "성능 저하"}
ACTION = {"P1": "즉시 자동 복구 + 담당자 호출",
          "P2": "자동 복구 시도 후 알림", "P3": "알림만 보내고 기록"}
BURST = 5        # 10분 안에 이만큼 쌓이면 집중 발생으로 본다
def load(path="events/events.jsonl"):     # JSON Lines 파일을 읽어 데이터프레임으로 만든다.
    rows = [json.loads(x) for x
            in Path(path).read_text(encoding="utf-8").splitlines()]
    df = pd.DataFrame(rows)
    df["occurred_at"] = pd.to_datetime(df["occurred_at"])
    return df
def classify(df):                         # 종류를 보고 심각도·원인·조치를 붙인다.
    df = df.copy()
    df["severity"] = df["kind"].map(SEVERITY).fillna("P3")
    df["cause"] = df["kind"].map(CAUSE).fillna("미분류")
    df["action"] = df["severity"].map(ACTION)
    return df
def group_burst(df, window="10min"):      # 같은 대상·종류가 짧은 시간에 몰린 것을 한 묶음으로 센다.
    g = (df.set_index("occurred_at")
           .groupby(["target", "kind", "severity", pd.Grouper(freq=window)])
           .size().rename("count").reset_index())
    g["is_burst"] = g["count"] >= BURST
    return g.sort_values("count", ascending=False)
if __name__ == "__main__":
    events = classify(load())
    print(f"분류 대상 : {len(events)}건")
    print(events["severity"].value_counts()
          .reindex(["P1", "P2", "P3"]).to_string())
    groups = group_burst(events)
    print(f"\n묶음 {len(groups)}개 / 집중 발생 "
          f"{int(groups['is_burst'].sum())}개")
    print(groups.head(3).to_string(index=False))
    events.to_csv("events/classified.csv", index=False, encoding="utf-8")
    print("\n저장 완료 : events/classified.csv")
