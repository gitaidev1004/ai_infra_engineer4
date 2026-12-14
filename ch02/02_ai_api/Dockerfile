# 파이썬 3.13 공식 이미지에서 시작한다
FROM python:3.13-slim

# 작업 폴더를 정한다
WORKDIR /srv

# 라이브러리를 먼저 설치한다 (코드보다 덜 바뀌므로 캐시가 잘 듣는다)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 애플리케이션 코드를 복사한다
COPY app ./app

# 8000번 포트로 서비스한다
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
