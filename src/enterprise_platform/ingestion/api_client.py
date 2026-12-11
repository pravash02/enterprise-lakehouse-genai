"""Resilient paginated REST ingestion. Uses JSONPlaceholder as a safe demo source."""
from __future__ import annotations
import logging
import time
from typing import Any
import requests
from requests import Response

logger = logging.getLogger(__name__)

class ApiClient:
    def __init__(self, base_url: str, timeout: int = 30, max_retries: int = 3, session: requests.Session | None = None):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.max_retries = max_retries
        self.session = session or requests.Session()
        self.session.headers.update({"Accept": "application/json", "User-Agent": "enterprise-lakehouse-genai/0.1"})

    def get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        url = f"{self.base_url}/{path.lstrip('/')}"
        for attempt in range(self.max_retries + 1):
            try:
                response: Response = self.session.get(url, params=params, timeout=self.timeout)
                if response.status_code == 429 or response.status_code >= 500:
                    response.raise_for_status()
                response.raise_for_status()
                return response.json()
            except requests.RequestException:
                if attempt >= self.max_retries:
                    logger.exception("API request failed after retries: %s", url)
                    raise
                delay = min(2 ** attempt, 10)
                logger.warning("API request failed; retrying in %ss (attempt %s)", delay, attempt + 1)
                time.sleep(delay)
        raise RuntimeError("Unreachable retry state")

    def fetch_all(self, path: str, page_size: int = 100) -> list[dict[str, Any]]:
        """Fetch records using JSONPlaceholder's _start/_limit pagination convention."""
        records: list[dict[str, Any]] = []
        offset = 0
        while True:
            page = self.get(path, params={"_start": offset, "_limit": page_size})
            if not isinstance(page, list) or not page:
                break
            records.extend(page)
            if len(page) < page_size:
                break
            offset += len(page)
        logger.info("Fetched %d records from %s", len(records), path)
        return records
