from enterprise_platform.quality.customer_rules import validate_customers


def test_customer_contract_separates_valid_and_rejected_rows():
    rows = [
        {"customer_id": 201, "name": " Rahul ", "country": " India ", "salary": 50000},
        {"customer_id": 202, "name": None, "country": "India", "salary": 60000},
        {"customer_id": None, "name": "Priya", "country": "India", "salary": 65000},
        {"customer_id": 204, "name": "John", "country": "USA", "salary": -1000},
    ]

    valid, rejected, result = validate_customers(rows)

    assert len(valid) == 1
    assert valid[0]["name"] == "Rahul"
    assert valid[0]["country"] == "INDIA"
    assert len(rejected) == 3
    assert result.total_records == 4
    assert result.valid_records == 1
    assert result.rejected_records == 3
    assert result.rejection_counts["Missing customer name"] == 1
    assert result.rejection_counts["Missing or invalid customer_id"] == 1
    assert result.rejection_counts["Invalid salary"] == 1
