"""NumPy 로 메트릭의 기초 통계와 분위수를 계산하는 프로그램."""
import numpy as np
import pandas as pd
df = pd.read_csv("data/metrics.csv", parse_dates=["ts"])
# ① 데이터프레임의 한 칸을 NumPy 배열로 꺼낸다
cpu = df["cpu"].to_numpy()
mem = df["mem"].to_numpy()
print(f"배열 모양 : {cpu.shape}  자료형 : {cpu.dtype}")
# ② 기초 통계 — 평균·표준편차·최솟값·최댓값
print("\n[CPU 기초 통계]")
print(f"  평균     : {cpu.mean():6.2f} %")
print(f"  표준편차 : {cpu.std(ddof=1):6.2f} %")
print(f"  최솟값   : {cpu.min():6.2f} %")
print(f"  최댓값   : {cpu.max():6.2f} %")
# ③ 분위수 — 운영에서는 평균보다 p95·p99 가 중요하다
q = np.percentile(cpu, [50, 90, 95, 99])
print("\n[CPU 분위수]")
for name, value in zip(["p50", "p90", "p95", "p99"], q):
    print(f"  {name} : {value:6.2f} %")
# ④ 조건에 맞는 값 세기 — 불린 배열의 합이 개수가 된다
over = cpu > 60
print(f"\n60% 초과 : {over.sum()}개 ({over.mean() * 100:.2f}%)")
# ⑤ 상관계수 — 1에 가까우면 두 지표가 함께 움직인다
print(f"CPU·메모리 상관계수 : {np.corrcoef(cpu, mem)[0, 1]:.3f}")
# ⑥ 1분 사이의 변화량 — 급등을 찾는 가장 단순한 방법
diff = np.diff(cpu)
idx = int(np.argmax(diff))
print(f"가장 급히 오른 지점 : {df['ts'][idx + 1]:%H:%M}  "
      f"+{diff[idx]:.2f}%p")
