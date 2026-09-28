
from pydantic import BaseModel


class IngestedFileSummary(BaseModel):
    filename: str
    detected_type: str
    record_count: int
