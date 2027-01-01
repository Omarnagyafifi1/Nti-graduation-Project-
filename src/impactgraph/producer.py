"""Direct Kafka producer for tower metrics and final calls."""


def publish_pending(
    topic: str,
    limit: int,
) -> int:
    """Send pending events with original IDs and keys. Return acknowledged count."""
    raise NotImplementedError("Architecture scaffold only")
