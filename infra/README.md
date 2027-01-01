# Local platform setup

These commands are for a future local deployment with Docker Compose v2, Linux containers and Python 3. Run them from the repository root. Builds need access to image and package registries. All runtime data stays on premises. The setup is intended for a local lab.

## Service map

| Service | Profile | Network names | Endpoint inside Docker | State |
| --- | --- | --- | --- | --- |
| Kafka | core | events | `kafka:9092` | Broker log and Connect topics |
| Debezium Connect | core | events, optional source | `connect:8083` | Offsets, configuration and status in Kafka |
| PostgreSQL | core | analytics | `postgres:5432` | Warehouse plus separate Airflow and Superset databases |
| Python simulator | tools | events, optional source | One-shot client | Outbox volume |
| Spark | tools | events, analytics, optional source | One-shot client | Raw files and checkpoints |
| Airflow | ui | analytics, web | `airflow:8080` | Scheduler metadata, user file and logs |
| Superset | ui | analytics, web | `superset:8088` | Dashboard metadata and home volume |
| Existing SQL Server | external | source | `db:1433` | Owned by the existing source project |

The three core services are enabled by default. The two internal networks separate Kafka traffic from analytics traffic. The web network lets the UIs publish only their loopback ports. Kafka, Connect and PostgreSQL have no published ports. Connect administration is reachable by peers on its networks. Use trusted project networks only.

## Prepare the local environment

```sh
python tools/init_env.py
docker compose --profile ui --profile tools config --quiet
```

The helper refuses to replace an existing `.env`. Keep the generated values private and retain them for recovery. Changing them after initialization does not rotate existing database and admin passwords.

## Start the isolated platform

```sh
docker compose up -d --build --wait
docker compose --profile ui up -d --build --wait
docker compose --profile tools run --rm --build simulator
docker compose --profile tools run --rm --build spark
```

The UI and client steps are optional. Both clients default to [TCP connectivity checks](../tools/check_network.py). They do not publish messages, load tables or submit Spark jobs. A successful connection check establishes reachability only. The Connect health check checks for the SQL Server plugin. It does not register a connector.

- Airflow is available at [localhost:8080](http://localhost:8080). The standalone simple auth manager stores generated user credentials in `/opt/airflow/state/users.json` inside the Airflow container. Keep the file private.
- Superset is available at [localhost:8088](http://localhost:8088). Use the local `admin` account and the generated `SUPERSET_ADMIN_PASSWORD`. After the reporting views exist, add PostgreSQL host `postgres`, port `5432`, database `impactgraph`, user `ig_reader` and the local `REPORTING_PASSWORD`. This connection is separate from Superset metadata.
- The PostgreSQL initializer runs on an empty volume only. The warehouse writer is `ig_writer`. The reader has access to future `mart` relations created by that writer. The metadata roles are `ig_airflow` and `ig_superset`.

## Attach the existing SQL Server if needed

The [source project](https://github.com/Omarnagyafifi1/Nti-graduation-Project-/tree/18566fdf84772231496e68dff602c25e3a9a1066) owns `db`, the loader and their volumes. The overlay joins the existing network on the same Docker host. Set `SOURCE_NETWORK` in `.env` to its actual name if it differs from `impactgraph_default`. Keep both Compose filenames in this order for operations in this mode.

```sh
docker compose -f compose.yaml -f compose.source.yaml --profile ui --profile tools config --quiet
docker compose -f compose.yaml -f compose.source.yaml --profile ui up -d --build --wait
docker compose -f compose.yaml -f compose.source.yaml --profile tools run --rm --build spark
docker compose -f compose.yaml -f compose.source.yaml --profile tools run --rm --build simulator
```

Only Connect, Spark and the simulator join the source network. These files supply no SQL Server credentials. The source database, ingestion service, CDC configuration and historical rows stay under separate control.

### Future CDC cutover

1. Back up and verify the source. Check SQL Server Agent, CDC readiness, permissions, certificate trust and an adequate retention window. Use separate accounts for extraction, capture and the two allowed simulator writes.
2. Pause writes and verify one consistent 34-table baseline. Preserve counts, identifiers, checksums and the cutover time.
3. Use [the connector template](debezium/sqlserver.json.example) only after provisioning capture for the two selected tables. Supply credentials privately and trust the SQL Server certificate for the configured host. The `no_data` setting assumes a complete baseline and a fresh, verified handoff.
4. Confirm the connector position, schema history and capture health before releasing writes. Never run the source loader's truncate-and-replace flow over CDC-tracked tables. Never skip a missing change range by resetting offsets.
5. Schedule just the 30 recurring tables. Keep direct metrics and final calls out of the recurring SQL extracts. See [routes.json](../config/routes.json) and the [acceptance scenarios](../tests/acceptance.md).

## Stop while retaining state

For the isolated setup use `docker compose --profile ui stop`. For the attached setup use `docker compose -f compose.yaml -f compose.source.yaml --profile ui stop`. Keep named volumes and separate backups of PostgreSQL, raw inputs, offsets, checkpoints, outbox and secrets. The broker's default retention is 72 hours. Monitor both Kafka and SQL Server CDC retention against the longest expected interruption.
