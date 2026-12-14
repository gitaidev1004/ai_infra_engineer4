"""실습용 운영 데이터를 난수 시드를 고정해 생성하는 프로그램."""
import numpy as np
import pandas as pd
SEED = 20260401    # 시드를 고정하면 늘 같은 값이 나온다
ROWS = 1440        # 1분 간격 24시간치
rng = np.random.default_rng(SEED)
# ① 시각 축 : 1분 간격으로 1,440개
ts = pd.date_range("2026-04-01 00:00", periods=ROWS, freq="1min")
# ② 하루 주기 : 새벽에 낮고 낮에 높은 사인 곡선
hour = ts.hour.to_numpy() + ts.minute.to_numpy() / 60
daily = 18 + 14 * np.sin((hour - 6) / 24 * 2 * np.pi)
# ③ 잡음 : 평균 0, 표준편차 2.5 인 정규분포
cpu = daily + rng.normal(0, 2.5, ROWS)
# ④ 이상 구간 : 세 군데에 급등을 심는다 {시작 분: 길이}
label = np.zeros(ROWS, dtype=int)
for start, span in {420: 12, 800: 18, 1180: 9}.items():
    cpu[start:start + span] += rng.uniform(45, 62, span)
    label[start:start + span] = 1
# ⑤ 범위를 현실에 맞게 자르고 메모리·응답 시간도 만든다
cpu = np.clip(cpu, 0.5, 100.0)
mem = np.clip(46 + 0.35 * cpu + rng.normal(0, 1.8, ROWS), 1, 100)
rt = np.clip(120 + 4.2 * cpu + rng.normal(0, 25, ROWS), 10, None)
df = pd.DataFrame({"ts": ts, "cpu": cpu.round(2), "mem": mem.round(2),
                   "resp_ms": rt.round(1), "label": label})
df.to_csv("data/metrics.csv", index=False, encoding="utf-8")
print(f"생성 완료 : data/metrics.csv  {len(df)}행")
print(f"이상 구간  : {int(label.sum())}개")
print(df.head(3).to_string(index=False))
