import json
import shutil
from pathlib import Path
from typing import Any, Dict, List

from src.config import Settings


class RawEventLoader:
    

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.raw_data_dir = settings.raw_data_dir
        self.processed_data_dir = settings.processed_data_dir

    def get_pending_raw_files(self) -> List[Path]:
        
        if not self.raw_data_dir.exists():
            return []

        return sorted(self.raw_data_dir.glob("*.jsonl"))

    def load_events_from_file(self, file_path: Path) -> List[Dict[str, Any]]:
        
        raw_events: List[Dict[str, Any]] = []

        with file_path.open("r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                line = line.strip()
                if not line:
                    continue

                try:
                    raw_event = json.loads(line)
                    raw_events.append(raw_event)
                except json.JSONDecodeError as exc:
                    print(
                        f"skipped invalid "
                        f"(file={file_path.name}, line={line_number}): {exc}"
                    )

        return raw_events

    def mark_file_processed(self, file_path: Path) -> Path:
        
        destination = self.processed_data_dir / file_path.name
        shutil.move(str(file_path), str(destination))
        return destination