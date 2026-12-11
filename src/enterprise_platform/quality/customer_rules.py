"""Pure-Python data contract for the Retail customer pipeline."""
from dataclasses import dataclass
from typing import Any


@dataclass
class CustomerQualityResult:
    total_records: int
    valid_records: int
    rejected_records: int
    rejection_counts: dict[str, int]


def validate_customers(
    records: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], CustomerQualityResult]:
    """Separate valid customer rows from rejected rows with explicit reasons."""
    valid: list[dict[str, Any]] = []
    rejected: list[dict[str, Any]] = []
    rejection_counts: dict[str, int] = {}

    for row in records:
        reasons: list[str] = []
        customer_id = row.get("customer_id")
        name = row.get("name")
        country = row.get("country")
        salary = row.get("salary")

        if not isinstance(customer_id, int) or isinstance(customer_id, bool):
            reasons.append("Missing or invalid customer_id")
        if not isinstance(name, str) or not name.strip():
            reasons.append("Missing customer name")
        if not isinstance(country, str) or not country.strip():
            reasons.append("Missing country")
        if not isinstance(salary, (int, float)) or isinstance(salary, bool) or salary <= 0:
            reasons.append("Invalid salary")

        if reasons:
            reason_text = ", ".join(reasons)
            rejected.append({**row, "rejection_reason": reason_text})
            for reason in reasons:
                rejection_counts[reason] = rejection_counts.get(reason, 0) + 1
        else:
            valid.append({**row, "name": name.strip(), "country": country.strip().upper()})

    result = CustomerQualityResult(
        total_records=len(records),
        valid_records=len(valid),
        rejected_records=len(rejected),
        rejection_counts=rejection_counts,
    )
    return valid, rejected, result
