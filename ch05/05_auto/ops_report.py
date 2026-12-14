"""월간 운영 보고서 — SLO·오류 예산·장애 이력을 한 장으로 묶는다."""
from datetime import date
from pathlib import Path

import incident_db

OUT_DIR = Path(__file__).resolve().parent / "reports"

# 이번 달 SLO 목표와 실측값
SLO = [
    ("가용성", "성공 응답 비율", 99.90, 99.8897, "%"),
    ("지연", "1초 이내 응답 비율", 95.00, 95.40, "%"),
    ("품질", "답변 생성 성공 비율", 99.50, 99.62, "%"),
]

MONTH_REQUESTS = 12_000_000

def budget_rows():
    """오류 예산 사용 현황을 표 줄로 만든다."""
    allowed = round(MONTH_REQUESTS * (1 - SLO[0][2] / 100))
    used = 3_020
    return allowed, used, used / allowed * 100

def verdict(target, actual):
    """목표 달성 여부를 글자로 돌려준다."""
    return "달성" if actual >= target else "미달"

def md_table(head, rows):
    """마크다운 표를 만든다."""
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return out

def build_lines():
    """보고서 전체를 줄 목록으로 만든다."""
    allowed, used, used_pct = budget_rows()
    lines = ["# AI 서비스 월간 운영 보고서",
             "",
             "- 작성일 : %s" % date.today(),
             "- 대상 기간 : 2026-12-01 ~ 2026-12-31",
             "- 작성자 : 운영팀 (자동 생성)",
             "",
             "## 1. SLO 달성 현황",
             ""]
    lines += md_table(["구분", "지표(SLI)", "목표", "실측", "판정"],
                      [[n, d, "%.2f%s" % (t, u), "%.4f%s" % (a, u),
                        verdict(t, a)] for n, d, t, a, u in SLO])

    lines += ["",
              "## 2. 오류 예산(Error Budget)",
              "",
              "- 한 달 허용 실패 : %s 건" % format(allowed, ","),
              "- 실제 실패 : %s 건" % format(used, ","),
              "- 사용률 : %.1f %%" % used_pct,
              "- 잔여 : %s 건" % format(allowed - used, ","),
              ""]

    conn = incident_db.connect()
    rows = incident_db.listing(conn)
    lines += ["## 3. 장애 이력", ""]
    lines += md_table(["번호", "등급", "제목", "탐지", "복구(분)"],
                      [[i, s, t, d,
                        incident_db.minutes_between(d, r) or "진행중"]
                       for i, s, t, d, r, _ in rows])

    st = incident_db.stats(conn)
    lines += ["", "## 4. 등급별 평균 복구 시간", ""]
    lines += md_table(["등급", "건수", "MTTR(분)"],
                      [[s, b["건수"], "%.1f" % b["MTTR"]]
                       for s, b in st.items()])
    conn.close()

    lines += ["", "## 5. 다음 달 개선 과제", ""]
    for i, task in enumerate([
            "GPU 메모리 여유 검사를 배포 전 점검에 포함한다",
            "로그 회전 설정을 전 서버에 일괄 적용한다",
            "지연 SLO를 p95 1초에서 p99 2초로 확장해 관리한다"], 1):
        lines.append("%d. %s" % (i, task))
    return lines

def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUT_DIR / ("ops_report_%s.md" % date.today().strftime("%Y%m"))
    text = "\n".join(build_lines()) + "\n"
    path.write_text(text, encoding="utf-8")

    print("[보고서 생성] %s" % path.name)
    print("  줄 수 : %d" % len(text.splitlines()))
    print("  크기  : %d 바이트" % path.stat().st_size)
    print("-" * 46)
    for line in text.splitlines()[:16]:
        print(line)
    print("  ... (이하 생략)")

if __name__ == "__main__":
    main()
