#!/bin/sh
# Only runs on an empty platform Postgres volume. Never connects to SQL Server.
set -eu
psql --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" -v ON_ERROR_STOP=1 <<'SQL'
\getenv writer WAREHOUSE_PASSWORD
\getenv reporter REPORTING_PASSWORD
\getenv af AIRFLOW_DB_PASSWORD
\getenv bi SUPERSET_DB_PASSWORD
CREATE ROLE ig_writer LOGIN PASSWORD :'writer';
CREATE ROLE ig_reader LOGIN PASSWORD :'reporter';
CREATE ROLE ig_airflow LOGIN PASSWORD :'af';
CREATE ROLE ig_superset LOGIN PASSWORD :'bi';
CREATE DATABASE airflow_meta OWNER ig_airflow;
CREATE DATABASE superset_meta OWNER ig_superset;
REVOKE CONNECT ON DATABASE airflow_meta, superset_meta, impactgraph, postgres FROM PUBLIC;
GRANT CONNECT ON DATABASE airflow_meta TO ig_airflow;
GRANT CONNECT ON DATABASE superset_meta TO ig_superset;
GRANT CONNECT ON DATABASE impactgraph TO ig_writer, ig_reader;
CREATE SCHEMA stg AUTHORIZATION ig_writer;
CREATE SCHEMA dw AUTHORIZATION ig_writer;
CREATE SCHEMA ops AUTHORIZATION ig_writer;
CREATE SCHEMA mart AUTHORIZATION ig_writer;
GRANT USAGE ON SCHEMA mart TO ig_reader;
ALTER DEFAULT PRIVILEGES FOR ROLE ig_writer IN SCHEMA mart GRANT SELECT ON TABLES TO ig_reader;
SQL
