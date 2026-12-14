"""수집 → 분류 → 알림 → 복구 → 기록을 한 번에 실행하는 본체."""
import argparse
import sys
import time
import event_classify
import event_collect
import notifier
import recovery
import recovery_log

AUTO_FIX = {"cpu_high": "ai-api", "app_error": "ai-api"}
def pipeline(dry_run=True, limit=3):
    raw = (event_collect.from_metrics("data/metrics.csv")
           + event_collect.from_log("data/app.log"))
    event_collect.save(raw)
    print(f"[1/5] 수집 : {len(raw)}건")
    events = event_classify.classify(event_classify.load())
    urgent = events[events["severity"].isin(["P1", "P2"])]
    print(f"[2/5] 분류 : 긴급 {len(urgent)}건 / 전체 {len(events)}건")
    done = 0
    for _, row in urgent.head(limit).iterrows():
        ev = row.to_dict()
        ev["occurred_at"] = str(ev["occurred_at"])  # JSON 변환용
        if notifier.should_send(f"{ev['target']}:{ev['kind']}"):
            notifier.send_webhook(ev, dry_run=dry_run)
        began = time.time()
        target = AUTO_FIX.get(ev["kind"])
        if target:
            ok, log = recovery.recover(target, dry_run=dry_run)
            result = "recovered" if ok else "failed"
            attempts = len(log)
        else:
            result, attempts = "skipped", 0
        recovery_log.record(ev, attempts, result,
                            time.time() - began, "자동 처리")
        done += 1
    print(f"[3/5] 알림 : {done}건   [4/5] 복구 : {done}건")
    print(f"[5/5] 기록 : {recovery_log.CSV_PATH}")
    return done
def main():
    ap = argparse.ArgumentParser(description="AIOps 장애 대응 본체")
    ap.add_argument("--apply", action="store_true", help="실제 수행")
    ap.add_argument("--limit", type=int, default=3, help="처리 건수")
    args = ap.parse_args()
    done = pipeline(dry_run=not args.apply, limit=args.limit)
    mode = "실제 수행" if args.apply else "연습 모드"
    print(f"\n처리 완료 {done}건 ({mode})")
    print(recovery_log.daily_report("2026-04-01"))
    return 0
if __name__ == "__main__":
    sys.exit(main())
