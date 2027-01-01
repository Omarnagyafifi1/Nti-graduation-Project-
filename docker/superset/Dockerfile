FROM apache/superset:6.0.0
USER root
RUN uv pip install --no-cache psycopg2-binary==2.9.10
COPY docker/superset/superset_config.py /app/impactgraph_config.py
COPY --chmod=0755 docker/superset/start.sh /app/start-impactgraph.sh
ENV SUPERSET_CONFIG_PATH=/app/impactgraph_config.py
USER superset
CMD ["/app/start-impactgraph.sh"]
