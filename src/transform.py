from datetime import datetime
from typing import Any, Dict, List


class EventTransformer:
    

    REQUIRED_COMMON_FIELDS = [
        "event_id",
        "event_time",
        "user_id",
        "session_id",
        "event_type",
        "device_type",
        "country",
    ]

    ALLOWED_EVENT_TYPES = {"page_view", "purchase", "error"}

    def transform_events(self, raw_events: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        
        normalized_records: List[Dict[str, Any]] = []

        for raw_event in raw_events:
            try:
                normalized = self.transform_single_event(raw_event)
                normalized_records.append(normalized)
            except ValueError as exc:
                
                print(f"transform skipped invalid event: {exc}")

        return normalized_records

    def transform_single_event(self, raw_event: Dict[str, Any]) -> Dict[str, Any]:
        
        self._validate_common_fields(raw_event)

        event_type = raw_event["event_type"]

        if event_type not in self.ALLOWED_EVENT_TYPES:
            raise ValueError(f"unsupported event_type: {event_type}")

        
        event_time = self._parse_event_time(raw_event["event_time"])

        normalized_record: Dict[str, Any] = {
            "event_id": raw_event["event_id"],
            "event_time": event_time,
            "user_id": raw_event["user_id"],
            "session_id": raw_event["session_id"],
            "event_type": event_type,
            "device_type": raw_event["device_type"],
            "country": raw_event["country"],
            "page_url": None,
            "referrer": None,
            "product_id": None,
            "amount": None,
            "currency": None,
            "error_code": None,
            "error_message": None,
        }

        if event_type == "page_view":
            self._validate_page_view_fields(raw_event)
            normalized_record["page_url"] = raw_event.get("page_url")
            normalized_record["referrer"] = raw_event.get("referrer")

        elif event_type == "purchase":
            self._validate_purchase_fields(raw_event)
            normalized_record["product_id"] = raw_event.get("product_id")
            normalized_record["amount"] = float(raw_event.get("amount"))
            normalized_record["currency"] = raw_event.get("currency")

        elif event_type == "error":
            self._validate_error_fields(raw_event)
            normalized_record["error_code"] = raw_event.get("error_code")
            normalized_record["error_message"] = raw_event.get("error_message")

        return normalized_record

    def _validate_common_fields(self, raw_event: Dict[str, Any]) -> None:
        
        for field_name in self.REQUIRED_COMMON_FIELDS:
            value = raw_event.get(field_name)
            if value is None or value == "":
                raise ValueError(f"missing required field: {field_name}")

    def _validate_page_view_fields(self, raw_event: Dict[str, Any]) -> None:
        
        if not raw_event.get("page_url"):
            raise ValueError("page_view event must have page_url")

    def _validate_purchase_fields(self, raw_event: Dict[str, Any]) -> None:
        
        if not raw_event.get("product_id"):
            raise ValueError("purchase event must have product_id")

        if raw_event.get("amount") is None:
            raise ValueError("purchase event must have amount")

        if not raw_event.get("currency"):
            raise ValueError("purchase event must have currency")

        amount = float(raw_event["amount"])
        if amount <= 0:
            raise ValueError("purchase amount must be greater than 0")

    def _validate_error_fields(self, raw_event: Dict[str, Any]) -> None:
        
        if not raw_event.get("error_code"):
            raise ValueError("error event must have error_code")

        if not raw_event.get("error_message"):
            raise ValueError("error event must have error_message")

    def _parse_event_time(self, event_time_str: str) -> datetime:
        
        try:
            normalized_str = event_time_str.replace("Z", "+00:00")
            return datetime.fromisoformat(normalized_str)
        except ValueError as exc:
            raise ValueError(f"invalid event_time format: {event_time_str}") from exc