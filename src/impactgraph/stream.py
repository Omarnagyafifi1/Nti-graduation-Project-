"""Spark Structured Streaming reads both event families from Kafka."""


def decode_record(
    topic: str,
    partition: int,
    offset: int,
    value: bytes | None,
) -> dict[str, object]:
    """Distinguish direct events, CDC before/after images, deletes and tombstones."""
    raise NotImplementedError("Architecture scaffold only")


def land_stream(
    topics: list[str],
    raw_path: str,
    checkpoint_path: str,
) -> None:
    """Keep the direct and CDC raw paths separate, with a checkpoint per query."""
    raise NotImplementedError("Architecture scaffold only")
