"""Bound replay to the smallest verified input range."""


def plan_replay(
    failed_attempt: str,
    available_ranges: list[str],
) -> list[str]:
    """Identify missing ranges. Escalate uncovered gaps instead of skipping them."""
    raise NotImplementedError("Architecture scaffold only")


def reconcile(
    publish_key: str,
    input_manifest: str,
) -> dict[str, int]:
    """Compare event identities, offsets, counts and rejects before release."""
    raise NotImplementedError("Architecture scaffold only")
