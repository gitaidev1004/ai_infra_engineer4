FROM python:3.13-slim
WORKDIR /app
# 의존성을 먼저 설치하면 소스만 바뀔 때 빌드가 빨라진다
RUN pip install --no-cache-dir \
    fastapi==0.115.6 "uvicorn[standard]==0.34.0" \
    prometheus-client==0.21.1
COPY app.py .
EXPOSE 8000
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
