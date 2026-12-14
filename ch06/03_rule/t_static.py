"""정적 임계치로 이상을 판정하는 프로그램."""
import pandas as pd

WARN, CRIT, HOLD = 50.0, 70.0, 3   # 주의·위험 임계치, 연속 횟수
df = pd.read_csv("data/metrics.csv", parse_dates=["ts"])

def grade(v):                             # 값 하나를 세 등급 가운데 하나로 바꾼다.
    return "CRIT" if v >= CRIT else ("WARN" if v >= WARN else "OK")

df["grade"] = df["cpu"].apply(grade)
print("[등급별 개수]")
print(df["grade"].value_counts()
        .reindex(["OK", "WARN", "CRIT"]).to_string())

# 연속 지속 조건 — 한 번 튄 값은 무시한다
over = (df["cpu"] >= WARN).astype(int)
run = over.groupby((over != over.shift()).cumsum()).cumsum()
df["fire"] = run >= HOLD
print(f"\n초과 {int(over.sum())}개 중 "
      f"{HOLD}회 연속 {int(df['fire'].sum())}개")

# 정답(label)과 비교해 채점한다
hit = int((df["fire"] & (df["label"] == 1)).sum())
miss = int((~df["fire"] & (df["label"] == 1)).sum())
fa = int((df["fire"] & (df["label"] == 0)).sum())
print(f"맞춤 {hit} / 놓침 {miss} / 헛경보 {fa}")

# 경보가 시작된 시각만 뽑는다
fired = df[df["fire"] & ~df["fire"].shift(fill_value=False)]
print("\n[경보 발생 시각]")
for _, r in fired.iterrows():
    print(f"  {r['ts']:%H:%M}  CPU {r['cpu']:5.1f}%  {r['grade']}")
