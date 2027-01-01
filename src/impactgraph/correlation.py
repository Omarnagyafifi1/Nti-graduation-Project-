"""Event-time linkage. Preserve the distinction between evidence and causation."""


def match_evidence(
    incident_key: str,
    event: dict[str, object],
    rule_version: str,
) -> dict[str, object] | None:
    """Match calls by tower/time and complaints by area/time with confidence."""
    raise NotImplementedError("Architecture scaffold only")


def measure_impact(
    incident_key: str,
    evidence: list[dict[str, object]],
) -> dict[str, int]:
    """Count distinct eligible calls, towers, customers and complaints separately."""
    raise NotImplementedError("Architecture scaffold only")
