# tests/test_dashboard.py
import pytest
from src.dashboard import generate_dashboard_html
import pandas as pd

@pytest.fixture
def mock_store(monkeypatch):
    mock_instance = type('MockDataStore', (), {})()
    mock_instance.equipment = pd.DataFrame({
        'equipment_id': ['EQ001'],
        'equipment_type': ['Transformer'],
        'location': ['Location1'],
        'installation_date': ['2020-01-01'],
        'status': ['Active'],
    })
    mock_instance.maintenance = [
        {'log_id': 1, 'equipment_id': 'EQ001', 'maintenance_type': 'Routine', 'date': '2023-01-01', 'status': 'Completed', 'cost': 100.0, 'next_scheduled': '2024-01-01', 'description': 'Checkup'},
    ]
    monkeypatch.setattr('src.dashboard.store', mock_instance)
    return mock_instance

def test_generate_dashboard_html(mock_store):
    response = generate_dashboard_html()
    assert response.status_code == 200
    html = response.body.decode('utf-8')
    assert "Utility Data Analysis and Insights" in html
    assert "Total Equipment:</strong> 1" in html

def test_generate_dashboard_html_error(monkeypatch):
    mock_instance = type('MockDataStore', (), {})()
    mock_instance.equipment = pd.DataFrame()
    mock_instance.maintenance = []
    monkeypatch.setattr('src.dashboard.store', mock_instance)
    response = generate_dashboard_html()
    html = response.body.decode('utf-8')
    assert "Error" in html
    assert "No equipment data available" in html