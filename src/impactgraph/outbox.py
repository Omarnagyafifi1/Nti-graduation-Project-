"""Durable local pending events for the two direct routes."""


def enqueue(
    event_id: str,
    topic: str,
    payload: bytes,
) -> None:
    """Persist once in SQLite before the first send attempt."""
    raise NotImplementedError("Architecture scaffold only")


def acknowledge(
    event_id: str,
    partition: int,
    offset: int,
) -> None:
    """Mark sent only after a broker acknowledgement."""
    raise NotImplementedError("Architecture scaffold only")
