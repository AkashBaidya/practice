# src/data_processor.py
import pandas as pd
import json
from pathlib import Path
from typing import List, Dict

DATA_DIR = Path(__file__).parent.parent / 'data'

class DataStore:
    def __init__(self):
        self.equipment: pd.DataFrame = self._load_equipment()
        self.maintenance: List[Dict] = self._load_maintenance()
        self.equipment_types: List[str] = self.equipment['equipment_type'].unique().tolist()
        self.locations: List[str] = self.equipment['location'].unique().tolist()
        self.maintenance_types: List[str] = list(set(log['maintenance_type'] for log in self.maintenance))
        self.logs_by_equipment: Dict[str, List[Dict]] = self._build_logs_by_equipment()

    def _load_equipment(self) -> pd.DataFrame:
        try:
            return pd.read_csv(DATA_DIR / 'equipment_inventory.csv')
        except FileNotFoundError:
            raise ValueError("Equipment inventory CSV file not found")
        except pd.errors.EmptyDataError:
            raise ValueError("Equipment inventory CSV file is empty")
        except Exception as e:
            raise ValueError(f"Error loading equipment CSV: {str(e)}")

    def _load_maintenance(self) -> List[Dict]:
        try:
            with open(DATA_DIR / 'maintenance_logs.json', 'r') as f:
                data = json.load(f)
                if not isinstance(data, list):
                    raise ValueError("Maintenance logs JSON must be a list")
                return data
        except FileNotFoundError:
            raise ValueError("Maintenance logs JSON file not found")
        except json.JSONDecodeError:
            raise ValueError("Invalid JSON in maintenance logs file")
        except Exception as e:
            raise ValueError(f"Error loading maintenance JSON: {str(e)}")

    def _build_logs_by_equipment(self) -> Dict[str, List[Dict]]:
        logs_dict = {}
        for log in self.maintenance:
            eq_id = log.get('equipment_id')
            if eq_id:
                if eq_id not in logs_dict:
                    logs_dict[eq_id] = []
                logs_dict[eq_id].append(log)
        return logs_dict

    def search(self, query: str) -> Dict[str, List]:
        query_lower = query.lower()
        equipment_results = self.equipment[
            self.equipment.apply(lambda row: any(query_lower in str(value).lower() for value in row), axis=1)
        ].to_dict(orient='records')
        
        maintenance_results = [
            log for log in self.maintenance 
            if any(query_lower in str(value).lower() for value in log.values())
        ]
        
        return {
            'equipment': equipment_results,
            'maintenance': maintenance_results
        }