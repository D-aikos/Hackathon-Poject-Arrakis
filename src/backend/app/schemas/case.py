from typing import Optional
from datetime import datetime
from pydantic import BaseModel

class Case(BaseModel):
    case_id: str
    name: str
    description: Optional[str] = None
    status: str
    created_at: datetime
