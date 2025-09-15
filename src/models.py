# src/models.py
from pydantic import BaseModel
from typing import List, Optional, Dict

# Optional: Data models for API responses

class Equipment(BaseModel):
    equipment_id: str
    equipment_type: str
    location: str
    manufacturer: str
    model: str
    installation_date: str
    status: str
    last_maintenance: str

class MaintenanceLog(BaseModel):
    log_id: str
    equipment_id: str
    maintenance_type: str
    date: str
    technician: str
    description: str
    status: str
    next_scheduled: Optional[str]
    parts_used: List[str]
    cost: float

class SearchResult(BaseModel):
    equipment: List[Dict]
    maintenance: List[Dict]