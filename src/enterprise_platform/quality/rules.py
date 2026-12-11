from dataclasses import dataclass
from typing import Any

@dataclass
class QualityResult:
    passed: bool
    total_records: int
    valid_records: int
    rejected_records: int
    errors: list[str]

def validate_posts(records: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]], QualityResult]:
    """Example data contract: id and userId are positive integers; title/body are non-empty."""
    valid, rejected, errors = [], [], []
    for index, row in enumerate(records):
        problems = []
        if not isinstance(row.get("id"), int) or row["id"] <= 0:
            problems.append("id must be a positive integer")
        if not isinstance(row.get("userId"), int) or row["userId"] <= 0:
            problems.append("userId must be a positive integer")
        if not isinstance(row.get("title"), str) or not row["title"].strip():
            problems.append("title must be non-empty")
        if not isinstance(row.get("body"), str) or not row["body"].strip():
            problems.append("body must be non-empty")
        if problems:
            rejected.append({**row, "_quality_errors": problems})
            errors.extend([f"record[{index}]: {problem}" for problem in problems])
        else:
            valid.append(row)
    result = QualityResult(not rejected, len(records), len(valid), len(rejected), errors)
    return valid, rejected, result
