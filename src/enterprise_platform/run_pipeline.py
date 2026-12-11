"""Local orchestration entry point. Fetches demo posts, validates, writes raw data and metrics."""
import argparse
import json
import logging
import time
from pathlib import Path
from enterprise_platform.config import settings
from enterprise_platform.ingestion.api_client import ApiClient
from enterprise_platform.ingestion.file_writer import write_jsonl
from enterprise_platform.quality.rules import validate_posts
from enterprise_platform.monitoring.metrics import PipelineMetrics, utc_now
from enterprise_platform.logging_config import configure_logging

logger = logging.getLogger(__name__)

def run() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", default="posts", choices=["posts"])
    args = parser.parse_args()
    configure_logging()
    started = time.perf_counter(); started_at = utc_now()
    client = ApiClient(settings.api_base_url, settings.api_timeout_seconds)
    records = client.fetch_all(f"/{args.source}", settings.api_page_size)
    valid, rejected, quality = validate_posts(records)
    raw_path = write_jsonl(records, settings.data_root / "bronze" / args.source, args.source)
    silver_path = write_jsonl(valid, settings.data_root / "quality" / "valid", "valid_posts")
    rejected_path = write_jsonl(rejected, settings.data_root / "quality" / "quarantine", "rejected_posts") if rejected else None
    elapsed = time.perf_counter() - started
    metrics = PipelineMetrics("api_posts_ingestion", "SUCCESS" if quality.passed else "COMPLETED_WITH_REJECTIONS",
        len(records), len(valid), len(rejected), round(elapsed, 3), started_at, utc_now())
    metrics.write(settings.data_root / "monitoring" / "pipeline_metrics.jsonl")
    summary = {"status": metrics.status, "records_read": len(records), "valid": len(valid), "rejected": len(rejected),
               "raw_file": str(raw_path), "valid_file": str(silver_path), "rejected_file": str(rejected_path) if rejected_path else None,
               "quality_errors": quality.errors[:10], "duration_seconds": metrics.duration_seconds}
    print(json.dumps(summary, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(run())
