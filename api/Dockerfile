FROM python:3.13-slim
WORKDIR /app
COPY api/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
 && useradd --uid 10001 --no-create-home mylabs \
 && install -d -o mylabs /dados
COPY api/app app
COPY conteudo /conteudo
ENV DADOS=/dados CONTEUDO=/conteudo PYTHONUNBUFFERED=1
USER mylabs
HEALTHCHECK --interval=15s --timeout=5s --start-period=10s \
  CMD ["python", "-c", "import urllib.request as u; u.urlopen('http://127.0.0.1:8000/api/saude', timeout=4)"]
# Só o Caddy alcança esta porta, por isso o cabeçalho com o IP de origem é confiável.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", \
     "--proxy-headers", "--forwarded-allow-ips", "*", "--no-server-header"]
