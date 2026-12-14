"""장애 심각도(S1~S4) 자동 판정 — 판단 기준을 코드로 적어 둔다."""
# 등급별 기준: (등급, 영향 비율 하한, 지연 배수 하한, 설명)
RULES = [
    ("S1", 50.0, 10.0, "전면 중단 또는 핵심 기능 불가"),
    ("S2", 10.0, 3.0, "상당수 사용자가 실패나 심한 지연을 겪음"),
    ("S3", 1.0, 1.5, "일부 사용자·일부 기능에 영향"),
    ("S4", 0.0, 1.0, "사용자 영향 없음 또는 내부 경고"),
]

# 등급별 대응 약속 (분)
SLA_MIN = {"S1": (5, 30), "S2": (15, 120),
           "S3": (60, 1440), "S4": (1440, 10080)}


def classify(error_rate_pct, latency_ratio, data_loss=False):
    """영향 비율과 지연 배수로 심각도를 정한다.

    error_rate_pct : 실패한 요청의 비율(%)
    latency_ratio  : 평소 응답 시간의 몇 배인가
    data_loss      : 데이터가 사라졌는가
    """
    if data_loss:                      # 자료 손실은 무조건 최고 등급
        return "S1", "데이터 손실 발생"

    for level, err_min, lat_min, desc in RULES:
        if error_rate_pct >= err_min or latency_ratio >= lat_min:
            return level, desc
    return "S4", "영향 없음"


def width(s):
    """한글은 두 칸을 차지하므로 화면 폭을 따로 계산한다."""
    return sum(2 if ord(ch) > 0x2000 else 1 for ch in s)


def lpad(s, n):
    """화면 폭 n칸에 맞춰 오른쪽을 빈칸으로 채운다(왼쪽 정렬)."""
    return s + " " * max(0, n - width(s))


def rpad(s, n):
    """화면 폭 n칸에 맞춰 왼쪽을 빈칸으로 채운다(오른쪽 정렬)."""
    return " " * max(0, n - width(s)) + s


def report(name, err, lat, loss=False):
    """한 건을 판정해 한 줄로 출력한다."""
    level, _ = classify(err, lat, loss)
    ack, fix = SLA_MIN[level]
    print("%s %6.2f%% %5.1f배 %4s %6d %7d"
          % (lpad(name, 22), err, lat, level, ack, fix))


def main():
    print(lpad("상황", 22) + rpad("실패율", 8) + rpad("지연", 8)
          + rpad("등급", 5) + rpad("접수분", 7) + rpad("복구분", 8))
    print("-" * 58)

    report("추론 API 전면 불능", 100.0, 1.0)
    report("GPU 2대 중 1대 정지", 62.0, 4.0)
    report("응답이 평소의 12배", 0.3, 12.0)
    report("일부 지역 요청 실패", 14.0, 1.2)
    report("특정 기능만 오류", 2.5, 1.1)
    report("로그 수집기 중단", 0.0, 1.0)
    report("기록 유실 발생", 0.1, 1.0, True)


if __name__ == "__main__":
    main()
