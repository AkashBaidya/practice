# src/api.py (updated)
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import StreamingResponse
from typing import Optional
from .data_processor import DataStore
import io
import pandas as pd

router = APIRouter(prefix="/api")

# Global store - loaded once at module import
try:
    store = DataStore()
except ValueError as e:
    raise RuntimeError(f"Failed to initialize data store: {str(e)}")

@router.get("/equipment")
def get_equipment():
    return store.equipment.to_dict(orient='records')

@router.get("/locations")
def get_locations():
    return store.locations

@router.get("/maintenance")
def get_maintenance():
    return store.maintenance

@router.get("/equipment/{equipment_id}/logs")
def get_equipment_logs(equipment_id: str):
    if equipment_id not in store.logs_by_equipment:
        raise HTTPException(status_code=404, detail="Equipment not found")
    return store.logs_by_equipment[equipment_id]

@router.get("/search")
def search(query: Optional[str] = Query(None)):
    if query is None or not query.strip():
        raise HTTPException(status_code=400, detail="Query parameter is required")
    return store.search(query)

# New endpoints for data export (bonus)
@router.get("/equipment/csv")
def export_equipment_csv():
    df = store.equipment
    stream = io.StringIO()
    df.to_csv(stream, index=False)
    response = StreamingResponse(iter([stream.getvalue()]), media_type="text/csv")
    response.headers["Content-Disposition"] = "attachment; filename=equipment_inventory.csv"
    return response

@router.get("/maintenance/csv")
def export_maintenance_csv():
    df = pd.DataFrame(store.maintenance)
    stream = io.StringIO()
    df.to_csv(stream, index=False)
    response = StreamingResponse(iter([stream.getvalue()]), media_type="text/csv")
    response.headers["Content-Disposition"] = "attachment; filename=maintenance_logs.csv"
    return response