"""Shared validation for batch and streaming records."""


def validate_record(
    record: dict[str, object],
    rule_version: str,
) -> tuple[str, list[str]]:
    """Classify once as valid, duplicate, pending or quarantined with reasons."""
    raise NotImplementedError("Architecture scaffold only")
