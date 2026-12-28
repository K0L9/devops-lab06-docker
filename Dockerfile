# Wersja zoptymalizowana. Porównanie wariantów: folder porownanie/

# --- Etap 1: instalacja bibliotek do osobnego katalogu /install ---
FROM python:3.12-alpine AS builder
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# --- Etap 2: obraz końcowy, tylko biblioteki i kod aplikacji ---
FROM python:3.12-alpine
LABEL org.opencontainers.image.source="https://github.com/K0L9/devops-lab06-docker"
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN adduser -D appuser
COPY --from=builder /install /usr/local
WORKDIR /srv
COPY app ./app
# Kontener nie działa jako root
USER appuser
EXPOSE 5000
HEALTHCHECK --interval=10s --timeout=5s --start-period=10s \
    CMD wget -q -O /dev/null http://127.0.0.1:5000/health || exit 1
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--access-logfile", "-", "app:create_app()"]
