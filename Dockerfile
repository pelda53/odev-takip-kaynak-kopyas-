FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8000 \
    SQLITE_PATH=/data/odevtakip.db

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py ./
COPY odevtakip ./odevtakip
COPY static ./static

# Root olmayan kullanıcı + yazılabilir veri klasörü (SQLite dosyası burada durur)
RUN useradd --create-home appuser && mkdir -p /data && chown appuser /data
USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=3s --start-period=15s --retries=3 \
  CMD python -c "import os,urllib.request; urllib.request.urlopen('http://127.0.0.1:' + os.environ.get('PORT','8000') + '/health', timeout=2)"

# --preload: veritabanı kurulumu ve örnek veri yalnızca bir kez (ana süreçte) çalışır
CMD ["sh", "-c", "exec gunicorn --preload --workers 2 --bind 0.0.0.0:${PORT} --error-logfile - app:app"]
