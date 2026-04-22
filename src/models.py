from dataclasses import asdict, dataclass
from typing import Any, Dict, Optional


@dataclass
class Event:
    

    event_id: str
    event_time: str
    user_id: str
    session_id: str
    event_type: str

    
    device_type: str
    country: str

    
    page_url: Optional[str] = None
    referrer: Optional[str] = None

    
    product_id: Optional[str] = None
    amount: Optional[float] = None
    currency: Optional[str] = None

    
    error_code: Optional[str] = None
    error_message: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        
        return asdict(self)