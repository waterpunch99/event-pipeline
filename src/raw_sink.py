import json
from datetime import datetime
from pathlib import Path
from typing import Iterable, List

from src.models import Event


class RawEventSink:
    

    def __init__(self, raw_data_dir: Path, file_prefix: str = "events") -> None:
        self.raw_data_dir = raw_data_dir
        self.file_prefix = file_prefix

    def write_events(self, events: Iterable[Event]) -> Path:
        
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        output_path = self.raw_data_dir / f"{self.file_prefix}_{timestamp}.jsonl"

        event_list: List[Event] = list(events)

        with output_path.open("w", encoding="utf-8") as file:
            for event in event_list:
                json_line = json.dumps(event.to_dict(), ensure_ascii=False)
                file.write(json_line + "\n")

        return output_path