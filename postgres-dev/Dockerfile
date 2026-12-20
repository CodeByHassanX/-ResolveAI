FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /work
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt && python -m pip check
COPY connection.py check.py models.py test_models.py alembic.ini ./
COPY alembic/ ./alembic/
# Use the matching Alembic release's generic template for future revisions.
RUN python -c "import alembic, pathlib, shutil; shutil.copy(pathlib.Path(alembic.__file__).parent / 'templates/generic/script.py.mako', 'alembic/script.py.mako')"
ENV PIP_NO_CACHE_DIR=1
USER 10001:10001
CMD ["python", "check.py"]
