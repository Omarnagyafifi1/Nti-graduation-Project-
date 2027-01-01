FROM python:3.12-slim
WORKDIR /opt/impactgraph
COPY docker/simulator/requirements.txt .
RUN pip install --no-cache-dir --only-binary=:all: -r requirements.txt && \
    useradd --create-home --uid 10001 producer && mkdir /state && chown producer /state
COPY tools/check_network.py .
COPY config/routes.json config/
COPY src/impactgraph/ src/impactgraph/
ENV PYTHONPATH=/opt/impactgraph/src PYTHONDONTWRITEBYTECODE=1
USER producer
CMD ["python", "/opt/impactgraph/check_network.py"]
