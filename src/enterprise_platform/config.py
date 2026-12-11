from dataclasses import dataclass
import os
from pathlib import Path

@dataclass(frozen=True)
class Settings:
    app_env: str = os.getenv("APP_ENV", "local")
    data_root: Path = Path(os.getenv("DATA_ROOT", "./data"))
    api_base_url: str = os.getenv("API_BASE_URL", "https://jsonplaceholder.typicode.com")
    api_timeout_seconds: int = int(os.getenv("API_TIMEOUT_SECONDS", "30"))
    api_page_size: int = int(os.getenv("API_PAGE_SIZE", "100"))

settings = Settings()
