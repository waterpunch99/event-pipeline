import random
from datetime import datetime, timedelta, timezone
from typing import List
from uuid import uuid4

from src.models import Event


class EventGenerator:
    

    EVENT_TYPES = ["page_view", "purchase", "error"]
    DEVICE_TYPES = ["mobile", "desktop", "tablet"]
    COUNTRIES = ["KR", "US", "JP", "SG"]
    PAGE_URLS = [
        "/",
        "/home",
        "/products",
        "/products/1001",
        "/checkout",
        "/help",
    ]
    REFERRERS = [
        "google",
        "direct",
        "newsletter",
        "instagram",
        "youtube",
    ]
    PRODUCT_IDS = ["SKU-1001", "SKU-1002", "SKU-1003", "SKU-1004"]
    ERROR_CODES = ["E400", "E401", "E404", "E500"]
    ERROR_MESSAGES = {
        "E400": "bad request",
        "E401": "unauthorized",
        "E404": "not found",
        "E500": "internal server error",
    }

    def __init__(self, seed: int = 42) -> None:
        
        self.random = random.Random(seed)

    def generate_events(self, count: int) -> List[Event]:
        
        events: List[Event] = []

        for _ in range(count):
            event_type = self.random.choices(
                population=self.EVENT_TYPES,
                weights=[0.6, 0.25, 0.15],  
                k=1,
            )[0]

            event = self._generate_single_event(event_type=event_type)
            events.append(event)

        return events

    def _generate_single_event(self, event_type: str) -> Event:
        
        base_kwargs = {
            "event_id": str(uuid4()),
            "event_time": self._random_event_time_iso(),
            "user_id": f"user_{self.random.randint(1, 20):03d}",
            "session_id": f"session_{self.random.randint(1, 50):03d}",
            "event_type": event_type,
            "device_type": self.random.choice(self.DEVICE_TYPES),
            "country": self.random.choice(self.COUNTRIES),
        }

        if event_type == "page_view":
            return Event(
                **base_kwargs,
                page_url=self.random.choice(self.PAGE_URLS),
                referrer=self.random.choice(self.REFERRERS),
            )

        if event_type == "purchase":
            return Event(
                **base_kwargs,
                product_id=self.random.choice(self.PRODUCT_IDS),
                amount=round(self.random.uniform(10.0, 300.0), 2),
                currency="USD",
            )

        if event_type == "error":
            error_code = self.random.choice(self.ERROR_CODES)
            return Event(
                **base_kwargs,
                error_code=error_code,
                error_message=self.ERROR_MESSAGES[error_code],
            )

        raise ValueError(f"Unsupported event type: {event_type}")

    def _random_event_time_iso(self) -> str:
        
        now = datetime.now(timezone.utc)
        minutes_ago = self.random.randint(0, 7 * 24 * 60)
        event_time = now - timedelta(minutes=minutes_ago)
        return event_time.isoformat()