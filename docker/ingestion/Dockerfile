FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 AS runtime

WORKDIR /app
RUN python -c "import urllib.request; urllib.request.urlretrieve('https://packages.microsoft.com/config/debian/13/packages-microsoft-prod.deb', '/tmp/ms.deb')" \
    && dpkg -i /tmp/ms.deb \
    && apt-get update \
    && ACCEPT_EULA=Y apt-get install -y --no-install-recommends msodbcsql18 libgssapi-krb5-2 \
    && rm -rf /var/lib/apt/lists/* /tmp/ms.deb

COPY docker/ingestion/requirements.txt .
RUN pip install --no-cache-dir --only-binary=:all: -r requirements.txt

FROM runtime
RUN install -d -m 0700 -o 10001 -g 10001 /var/opt/impactgraph-backups
ENV PYTHONPATH=/app/src PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY src/impactgraph_generator/source_schema.py src/impactgraph_generator/
COPY config/schema.json config/source_counts.json config/
COPY sql/ sql/
COPY docker/ingestion/*.py ./
USER 10001:10001
ENTRYPOINT ["python", "ingest.py"]
