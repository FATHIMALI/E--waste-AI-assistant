from pydantic import BaseModel
from typing import List, Optional
from enum import Enum

class HazardLevel(str, Enum):
    LOW = "Low"
    MODERATE = "Moderate"
    HIGH = "High"
    CRITICAL = "Critical"

class EwasteQuery(BaseModel):
    query: str
    device_type: Optional[str] = None

class EwasteResponse(BaseModel):
    device_type: str
    hazard_level: str
    hazard_materials: List[str]
    disposal_method: str
    recycling_recommendation: str
    regulations: List[str]
    confidence_score: float = 0.85