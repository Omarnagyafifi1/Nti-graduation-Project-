FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 AS python
FROM postgres:17@sha256:223efeb196329b55b3b9a13db144956411dbc18e727e59f681c3e0aede6475cf
COPY --from=python /usr/local/ /usr/local/
WORKDIR /app
COPY docker/ingestion/requirements.txt .
RUN python -m pip install --no-cache-dir --only-binary=:all: -r requirements.txt
ENV PYTHONPATH=/app/src PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY src/impactgraph_generator/source_schema.py src/impactgraph_generator/
COPY config/schema.json config/source_counts.json config/
COPY docker/ingestion/*.py ./
USER 10001:10001
ENTRYPOINT ["python","ingest.py"]
CMD ["load"]
