from dataclasses import dataclass
from pathlib import Path
import os
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

@dataclass(frozen=True)
class Settings:
    database_path: Path
    llm_provider: str
    llm_model: str
    llm_api_key: str
    max_rows: int
    sql_timeout_seconds: int
    max_correction_attempts: int

def get_settings() -> Settings:
    db_path = Path(os.getenv("DATABASE_PATH", "data/olist.sqlite"))
    if not db_path.is_absolute():
        db_path = PROJECT_ROOT / db_path
    return Settings(
        database_path=db_path,
        llm_provider=os.getenv("LLM_PROVIDER", "openai"),
        llm_model=os.getenv("LLM_MODEL", ""),
        llm_api_key=os.getenv("LLM_API_KEY", ""),
        max_rows=max(1, min(int(os.getenv("MAX_ROWS", "1000")), 10000)),
        sql_timeout_seconds=max(1, min(int(os.getenv("SQL_TIMEOUT_SECONDS", "10")), 60)),
        max_correction_attempts=max(0, min(int(os.getenv("MAX_CORRECTION_ATTEMPTS", "2")), 3)),
    )
