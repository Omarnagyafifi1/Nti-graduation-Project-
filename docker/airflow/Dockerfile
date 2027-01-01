FROM apache/airflow:3.1.6-python3.12
USER root
RUN mkdir -p /opt/airflow/state /opt/airflow/logs && chown airflow:0 /opt/airflow/state /opt/airflow/logs
COPY --chown=airflow:0 dags/ /opt/airflow/dags/
USER airflow
CMD ["standalone"]
