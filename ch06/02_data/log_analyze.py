"""Pandas 로 로그를 읽어 레벨·경로별로 집계하는 프로그램."""
from pathlib import Path
import pandas as pd
PATTERN = (r"^(?P<ts>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) "
           r"(?P<level>\w+)\s+(?P<path>\S+) took=(?P<took>\d+)ms "
           r"(?P<msg>.+)$")
# ① 로그 파일을 한 줄씩 그대로 읽어 들인다
text = Path("data/app.log").read_text(encoding="utf-8")
raw = pd.Series(text.splitlines(), name="line")
print(f"읽은 줄 수 : {len(raw)}")
# ② 정규식으로 다섯 개 칸으로 쪼갠다
df = raw.str.extract(PATTERN)
df["ts"] = pd.to_datetime(df["ts"])
df["took"] = df["took"].astype(int)
print(f"해석 성공  : {df['level'].notna().sum()}줄")
# ③ 레벨별 건수와 평균 응답 시간
by_level = df.groupby("level").agg( 건수=("level", "size"),
    평균ms=("took", "mean"), 최대ms=("took", "max")).round(1)
print("\n[레벨별 집계]")
print(by_level.to_string())
# ④ 경로별 오류 건수 — 오류만 걸러 센다
errors = df[df["level"] == "ERROR"]
print("\n[경로별 오류 건수]")
print(errors["path"].value_counts().to_string())
# ⑤ 1시간 단위로 묶어 오류 추이를 본다
hourly = errors.set_index("ts").resample("1h").size()
print("\n[시간대별 오류 상위 3개]")
print(hourly.sort_values(ascending=False).head(3).to_string())
