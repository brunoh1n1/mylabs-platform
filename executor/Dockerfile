FROM python:3.13-slim
WORKDIR /app
COPY executor/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY executor/executor.py .
HEALTHCHECK --interval=15s --timeout=5s --start-period=10s \
  CMD ["python", "-c", "import urllib.request as u; u.urlopen('http://127.0.0.1:9000/saude', timeout=4)"]
CMD ["python", "executor.py"]
