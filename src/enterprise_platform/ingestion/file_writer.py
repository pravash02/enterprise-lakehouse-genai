import json
from pathlib import Path
from typing import Any
from datetime import datetime, timezone

def write_jsonl(records: list[dict[str, Any]], output_dir: Path, source: str) -> Path:
    """Persist immutable raw records with an ingestion timestamp."""
    output_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    target = output_dir / f"{source}_{stamp}.jsonl"
    with target.open("w", encoding="utf-8") as handle:
        for record in records:
            payload = {**record, "_ingested_at": stamp, "_source": source}
            handle.write(json.dumps(payload, ensure_ascii=False) + "\n")
    return target
