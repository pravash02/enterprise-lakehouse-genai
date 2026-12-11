from enterprise_platform.quality.rules import validate_posts

def test_validate_posts_separates_valid_and_invalid_records():
    records = [
        {"id": 1, "userId": 2, "title": " valid ", "body": "body"},
        {"id": -1, "userId": 2, "title": "", "body": "body"},
    ]
    valid, rejected, result = validate_posts(records)
    assert len(valid) == 1
    assert len(rejected) == 1
    assert result.total_records == 2
    assert result.valid_records == 1
    assert result.rejected_records == 1
    assert not result.passed
