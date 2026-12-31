"""SQL Server JDBC extraction. Historical and recurring scopes differ."""


def extract_snapshot(
    snapshot_id: str,
    tables: list[str],
    raw_path: str,
) -> str:
    """Return the manifest location for one fixed snapshot and its partitions."""
    raise NotImplementedError("Architecture scaffold only")


def verify_manifest(
    manifest_path: str,
) -> None:
    """Require complete keys, row counts and checksums before publishing."""
    raise NotImplementedError("Architecture scaffold only")
