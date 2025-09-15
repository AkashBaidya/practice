# tests/test_api.py (updated)
import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_get_equipment():
    response = client.get("/api/equipment")
    assert response.status_code == 200
    assert len(response.json()) == 10

def test_get_locations():
    response = client.get("/api/locations")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
    assert len(response.json()) > 0

def test_get_maintenance():
    response = client.get("/api/maintenance")
    assert response.status_code == 200
    assert len(response.json()) == 7

def test_get_equipment_logs():
    response = client.get("/api/equipment/EQ001/logs")
    assert response.status_code == 200
    assert len(response.json()) == 1

    response = client.get("/api/equipment/INVALID/logs")
    assert response.status_code == 404

def test_search():
    response = client.get("/api/search?query=transformer")
    assert response.status_code == 200
    assert len(response.json()['equipment']) > 0

    response = client.get("/api/search")
    assert response.status_code == 400

def test_root_dashboard():
    response = client.get("/")
    assert response.status_code == 200
    assert "Utility Data Analysis and Insights" in response.text
    assert "Equipment Status Distribution" in response.text
    # Check for error handling (simulate by assuming data is loaded correctly)

def test_export_equipment_csv():
    response = client.get("/api/equipment/csv")
    assert response.status_code == 200
    assert response.headers["Content-Type"] == "text/csv; charset=utf-8"
    assert "attachment; filename=equipment_inventory.csv" in response.headers["Content-Disposition"]
    content = response.content.decode()
    lines = content.splitlines()
    assert len(lines) == 11  # header + 10 rows

def test_export_maintenance_csv():
    response = client.get("/api/maintenance/csv")
    assert response.status_code == 200
    assert response.headers["Content-Type"] == "text/csv; charset=utf-8"
    assert "attachment; filename=maintenance_logs.csv" in response.headers["Content-Disposition"]
    content = response.content.decode()
    lines = content.splitlines()
    assert len(lines) == 8  # header + 7 rows