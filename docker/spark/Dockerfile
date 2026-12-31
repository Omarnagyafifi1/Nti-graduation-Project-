FROM maven:3.9-eclipse-temurin-17 AS drivers
WORKDIR /drivers
COPY docker/spark/pom.xml .
RUN mvn -B -q org.apache.maven.plugins:maven-dependency-plugin:3.8.1:copy-dependencies \
    -DincludeScope=runtime -DoutputDirectory=/drivers/lib \
    -DincludeArtifactIds=spark-sql-kafka-0-10_2.12,spark-token-provider-kafka-0-10_2.12,kafka-clients,commons-pool2,mssql-jdbc,postgresql

FROM apache/spark:3.5.5-python3
USER root
COPY --from=drivers /drivers/lib/ /opt/spark/jars/
RUN mkdir -p /data/raw /data/checkpoints /opt/impactgraph && \
    chown -R spark:root /data /opt/impactgraph
WORKDIR /opt/impactgraph
COPY tools/check_network.py .
COPY config/routes.json config/
COPY src/impactgraph/ src/impactgraph/
ENV PYTHONPATH=/opt/impactgraph/src
USER spark
CMD ["python3", "/opt/impactgraph/check_network.py"]
