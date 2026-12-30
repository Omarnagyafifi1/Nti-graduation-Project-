FROM mcr.microsoft.com/mssql/server:2025-latest@sha256:8b39805405ae65bd6342cc9e848ee8fe33f7af819b85899654610c368ebfb901
USER root
RUN install -d -m 0700 -o 10001 -g 10001 /var/opt/impactgraph-backups
USER mssql
