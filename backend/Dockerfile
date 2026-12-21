FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app/backend
ARG REQUIREMENTS=requirements.txt
COPY requirements*.txt ./
RUN pip install --no-cache-dir -r "$REQUIREMENTS" && useradd --uid 10001 --create-home appuser && mkdir -p /app/data/state && chown -R appuser:appuser /app
COPY resolveai ./resolveai
USER appuser
EXPOSE 8000
HEALTHCHECK --start-period=30s --interval=10s --timeout=5s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3)"
CMD ["python", "-m", "uvicorn", "resolveai.app:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000"]
