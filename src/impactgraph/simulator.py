"""Synthetic events only. Exclude phone numbers, names and complaint text."""


def build_round(
    round_id: str,
    tower_id: int,
    area_id: int,
    start_utc: str,
) -> list[dict[str, object]]:
    """Plan degradation, failed calls, complaints and recovery with stable IDs."""
    raise NotImplementedError("Architecture scaffold only")


def write_case_change(
    table: str,
    change: dict[str, object],
) -> None:
    """Reserve SQL writes for CRM complaints and recorded incidents only."""
    raise NotImplementedError("Architecture scaffold only")
