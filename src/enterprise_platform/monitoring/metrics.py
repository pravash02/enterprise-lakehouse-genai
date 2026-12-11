from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
from pathlib import Path

@dataclass
class PipelineMetrics:
    pipeline_name: str
    status: str
    records_read: int
    records_written: int
    records_rejected: int
    duration_seconds: float
    started_at_utc: str
    completed_at_utc: str

    def write(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(asdict(self)) + "\n")


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()
