FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
WORKDIR /app
RUN groupadd --system app && useradd --system --gid app --create-home app
COPY requirements.txt pyproject.toml ./
RUN pip install --no-cache-dir -r requirements.txt
COPY projects ./projects
COPY DATA_AND_VALIDATION.md SECURITY.md ./
RUN mkdir -p /app/data && chown -R app:app /app
USER app
EXPOSE 8011
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8011/health', timeout=3)"
CMD ["uvicorn", "projects.reguladocs.app.main:app", "--host", "0.0.0.0", "--port", "8011"]
