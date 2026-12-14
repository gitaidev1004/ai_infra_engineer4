"""계측한 API에 요청을 여러 번 보내 Trace를 쌓는다."""
import random
import time
import requests
URL = "http://localhost:8000/v1/chat"
PROMPTS = ["오늘 서울 날씨 알려 줘",
           "리스트와 튜플의 차이를 설명해 줘",
           "분산 추적이 무엇인지 쉽게 알려 줘",
           "GPU 메모리 부족 오류를 해결하는 방법은?"]
ok, fail = 0, 0
for i in range(30):
    body = {"prompt": random.choice(PROMPTS), "top_k": random.randint(3, 8)}
    try:
        t0 = time.time()
        res = requests.post(URL, json=body, timeout=10)   # timeout은 꼭 넣는다
        data = res.json()
        ok += 1
        print("[%2d] %4.0fms  tokens=%3d  trace_id=%s"
              % (i + 1, (time.time() - t0) * 1000,
                 data["output_tokens"], data["trace_id"][:16]))
    except Exception as exc:                 # 연결 실패도 기록으로 남긴다
        fail += 1
        print("[%2d] 실패 : %s" % (i + 1, exc))
    time.sleep(0.2)
print("\n성공 %d건 / 실패 %d건" % (ok, fail))
