FROM python:3.12-slim
LABEL org.opencontainers.image.source="https://github.com/Nadamarnissi/taskflow-devops"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DATABASE_URL=sqlite:////tmp/taskflow.db

WORKDIR /app

# Installer les dépendances avant le code pour optimiser le cache.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Exécuter l'application avec un utilisateur non-root.
RUN useradd --create-home --uid 10001 appuser

COPY --chown=appuser:appuser app/ ./app/

USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3)" || exit 1

CMD ["sh", "-c", "python -m app.init_db && exec python -m uvicorn app.main:app --host 0.0.0.0 --port 8000"]