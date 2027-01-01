"""Publish verified batches to the dimensional warehouse."""


def publish(
    publish_key: str,
    staging_version: str,
    attempt_id: str,
) -> None:
    """Merge only newer versions and record publication in one transaction."""
    raise NotImplementedError("Architecture scaffold only")
