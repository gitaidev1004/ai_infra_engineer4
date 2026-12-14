"""상태 점검 — '살아 있는가'와 '제대로 일하는가'를 나누어 확인한다."""
import json, shutil, time
import urllib.error, urllib.request

BASE = "http://127.0.0.1:8008"
TIMEOUT = 3.0                       # 3초 안에 답하지 않으면 실패로 본다

# 판정 기준 — 이 숫자를 넘으면 경고로 본다
LIMIT = {"p95_latency_ms": 1_000.0, "gpu_util_pct": 90.0, "disk_pct": 80.0}

def get_json(path):
    """주소를 호출해 (성공여부, 걸린시간ms, 내용)을 돌려준다."""
    url = BASE + path
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(url, timeout=TIMEOUT) as res:
            body = json.loads(res.read().decode("utf-8"))
            took = (time.perf_counter() - start) * 1000
            return res.status == 200, took, body
    except urllib.error.URLError as e:
        took = (time.perf_counter() - start) * 1000
        return False, took, {"error": str(e.reason)}
    except Exception as e:                       # 그 밖의 모든 실패
        return False, (time.perf_counter() - start) * 1000, {"error": str(e)}

def pad(s, n):
    """한글을 두 칸으로 계산해 화면 폭을 맞춘다."""
    w = sum(2 if ord(ch) > 0x2000 else 1 for ch in s)
    return s + " " * max(0, n - w)

def check_alive():
    """1단계 — 살아 있는가. /health 가 200을 주는지 본다."""
    ok, took, body = get_json("/health")
    return {"name": "생존(/health)", "ok": ok,
            "value": "%.0f ms" % took,
            "note": body.get("status", body.get("error", "?"))}

def check_quality():
    """2단계 — 제대로 일하는가. /metrics 값을 기준과 견준다."""
    ok, _, body = get_json("/metrics")
    rows = []
    if not ok:
        return [{"name": "지표(/metrics)", "ok": False,
                 "value": "-", "note": "수집 실패"}]

    err_rate = body["errors_total"] / body["requests_total"] * 100
    rows.append({"name": "오류율", "ok": err_rate < 0.1,
                 "value": "%.3f %%" % err_rate, "note": "기준 0.100 % 미만"})

    for key in ("p95_latency_ms", "gpu_util_pct"):
        val = body[key]
        rows.append({"name": key, "ok": val < LIMIT[key],
                     "value": "%.1f" % val,
                     "note": "기준 %.1f 미만" % LIMIT[key]})
    return rows

def check_disk(path="/"):
    """3단계 — 담을 자리가 있는가. 디스크 사용률을 본다."""
    total, used, _ = shutil.disk_usage(path)
    pct = used / total * 100
    return {"name": "디스크 사용률", "ok": pct < LIMIT["disk_pct"],
            "value": "%.1f %%" % pct,
            "note": "기준 %.1f %% 미만" % LIMIT["disk_pct"]}

def run_all():
    """모든 점검을 수행해 결과 목록을 돌려준다."""
    rows = [check_alive()] + check_quality() + [check_disk()]
    return rows

def main():
    rows = run_all()
    stamp = time.strftime("%Y-%m-%d %H:%M:%S")

    print("[서비스 상태 점검] %s" % stamp)
    print("-" * 56)
    for r in rows:
        mark = "정상" if r["ok"] else "이상"
        print(pad(r["name"], 18) + pad(r["value"], 11)
              + pad(mark, 6) + r["note"])
    print("-" * 56)

    bad = [r["name"] for r in rows if not r["ok"]]
    if bad:
        print("판정 : 이상 %d건 — %s" % (len(bad), ", ".join(bad)))
    else:
        print("판정 : 모든 항목 정상")
    return rows

if __name__ == "__main__":
    main()
