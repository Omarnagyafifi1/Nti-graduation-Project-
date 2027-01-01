#!/usr/bin/env bash
# Check for the actual connector plugin without registering a source.
set -eu
exec 3<>/dev/tcp/127.0.0.1/8083
printf 'GET /connector-plugins HTTP/1.0\r\nHost: localhost\r\nConnection: close\r\n\r\n' >&3
grep -Fq 'io.debezium.connector.sqlserver.SqlServerConnector' <&3
