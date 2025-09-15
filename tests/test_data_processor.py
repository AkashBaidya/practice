# tests/test_data_processor.py
import pytest
from src.data_processor import DataStore

@pytest.fixture
def data_store():
    return DataStore()

def test_load_equipment(data_store):
    assert len(data_store.equipment) == 10  # From sample data
    assert 'equipment_id' in data_store.equipment.columns

def test_load_maintenance(data_store):
    assert len(data_store.maintenance) == 7  # From sample data
    assert 'log_id' in data_store.maintenance[0]

def test_extract_entities(data_store):
    assert len(data_store.equipment_types) > 0
    assert len(data_store.locations) > 0
    assert len(data_store.maintenance_types) > 0

def test_logs_by_equipment(data_store):
    assert 'EQ001' in data_store.logs_by_equipment
    assert len(data_store.logs_by_equipment['EQ001']) == 1

def test_search(data_store):
    results = data_store.search("transformer")
    assert len(results['equipment']) > 0
    assert any('Transformer' in eq['equipment_type'] for eq in results['equipment'])