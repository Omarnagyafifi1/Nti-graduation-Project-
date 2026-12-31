# ImpactGraph | On-premises hybrid architecture

**Proposed design, documentation only.** The [Arabic design guide (PDF)](impactgraph-design-ar.pdf) covers source ownership, recovery, dimensional modeling and acceptance tests. [Open the full-size diagram](impactgraph-hybrid.png).

![Three paths converge in a local archive, then validated events feed shared dimensions, incident impact and SLA reporting](impactgraph-hybrid.png)

## One owner per incoming record

The [SQL Server source branch](https://github.com/Omarnagyafifi1/Nti-graduation-Project-/tree/18566fdf84772231496e68dff602c25e3a9a1066) defines 34 tables with 3,000,000 synthetic rows. With writers paused, take one consistent baseline of all 34. Start a new Debezium connector with no data snapshot only after verifying the baseline and CDC coverage. Confirm its starting position before enabling the writers.

| Ongoing route | Scope after cutover | Resume from |
| --- | --- | --- |
| Direct Kafka | New tower measurements and finalized calls come from Python only | Persisted pending events with stable IDs. Resend unacknowledged events and deduplicate at the sink. |
| SQL Server CDC | Changes to `crm.complaints` and `monitoring.network_incidents` | Connector offsets, schema history and retained CDC changes. Check available LSNs first. |
| Batch | Remaining 30 tables via Airflow and Spark JDBC | Verified snapshot ID, partitions and manifest. Restart the snapshot if it changed. |

The source loader replaces changed CSV bundles using [TRUNCATE](https://github.com/Omarnagyafifi1/Nti-graduation-Project-/blob/18566fdf84772231496e68dff602c25e3a9a1066/docker/ingestion/ingest.py#L64). Keep that replacement path away from CDC-enabled tables. New direct events do not have a second copy in the SQL Server source.

## Warehouse decision

Use a **Kimball bus with conformed dimensions** in PostgreSQL. Keep calls, metrics, complaints, incidents and contract periods at separate grains. Aggregate each type of evidence before combining results. A complaint matched by area and time is a candidate association.

Hybrid describes the three ingestion routes. A combined Inmon and Kimball warehouse would introduce a separate normalized enterprise layer. Reconsider Data Vault if independent sources with conflicting business keys or source-by-source historical audit requirements make its additional modeling and loading effort worthwhile.

## Recovery boundary

Keep separate local Parquet paths for the three routes, durable Spark checkpoints and off-host backups. Publish results and a unique publication record in one transaction. Reconcile keys and coverage before replacing the last verified dashboard view. Current-state snapshots cannot recover missing intermediate events. A one-host demo does not provide host failover.

## Further reading

- [Design guide in Arabic](impactgraph-design-ar.pdf) · pp. 2–4 for cutover, pp. 5–9 for model selection and a worked case, pp. 10–13 for recovery, deployment and tests, p. 14 for references.
- Ralph Kimball and Margy Ross, *The Data Warehouse Toolkit*, 3rd edition, chapters 1, 2 and 11. See the [Kimball Group bus architecture](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/kimball-data-warehouse-bus-architecture/).
- [Data Vault integration and dimensional marts](https://aws.amazon.com/blogs/big-data/design-and-build-a-data-vault-model-in-amazon-redshift-from-a-transactional-database/) for the additional comparison.
- [Signal360 reference project](https://github.com/ahmadmbadreldin/telecom-data-pipeline/tree/afcf48497908e31eb3376570475df37bf91b3b8a) for the comparison with its cloud and local architecture.
