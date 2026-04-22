import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class Settings:
    

    app_env: str
    event_count: int

    postgres_db: str
    postgres_user: str
    postgres_password: str
    postgres_host: str
    postgres_port: int

    raw_data_dir: Path
    processed_data_dir: Path
    chart_output_dir: Path
    raw_file_prefix: str

    enable_s3_upload: bool
    aws_region: str
    s3_bucket_name: str
    s3_raw_prefix: str


def _get_bool_env(name: str, default: str = "false") -> bool:
    
    value = os.getenv(name, default).strip().lower()
    return value in {"1", "true", "yes", "y", "on"}


def get_settings() -> Settings:
    
    return Settings(
        app_env=os.getenv("APP_ENV", "local"),
        event_count=int(os.getenv("EVENT_COUNT", "100")),
        postgres_db=os.getenv("POSTGRES_DB", "event_pipeline"),
        postgres_user=os.getenv("POSTGRES_USER", "postgres"),
        postgres_password=os.getenv("POSTGRES_PASSWORD", "postgres"),
        postgres_host=os.getenv("POSTGRES_HOST", "db"),
        postgres_port=int(os.getenv("POSTGRES_PORT", "5432")),
        raw_data_dir=Path(os.getenv("RAW_DATA_DIR", "/app/data/raw")),
        processed_data_dir=Path(os.getenv("PROCESSED_DATA_DIR", "/app/data/processed")),
        chart_output_dir=Path(os.getenv("CHART_OUTPUT_DIR", "/app/charts")),
        raw_file_prefix=os.getenv("RAW_FILE_PREFIX", "events"),
        enable_s3_upload=_get_bool_env("ENABLE_S3_UPLOAD", "false"),
        aws_region=os.getenv("AWS_REGION", "ap-northeast-2"),
        s3_bucket_name=os.getenv("S3_BUCKET_NAME", ""),
        s3_raw_prefix=os.getenv("S3_RAW_PREFIX", "raw/events/"),
    )


def ensure_local_directories(settings: Settings) -> None:
    
    settings.raw_data_dir.mkdir(parents=True, exist_ok=True)
    settings.processed_data_dir.mkdir(parents=True, exist_ok=True)
    settings.chart_output_dir.mkdir(parents=True, exist_ok=True)