"""Contract-aware SLA measurement at contract, target and period grain."""


def evaluate_period(
    contract_id: int,
    target_id: int,
    period_start: str,
    period_end: str,
) -> dict[str, object]:
    """Use effective targets and exclusions. Distinguish missing terms from missing data."""
    raise NotImplementedError("Architecture scaffold only")
