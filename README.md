# Utility Infrastructure Knowledge Extraction API

## Project Overview

This application is a FastAPI-based system designed for a utility
company to digitize and extract knowledge from infrastructure reports
and maintenance logs. It processes data from JSON and CSV files,
extracts key entities (equipment types, locations, maintenance
activities), and provides a REST API for querying the processed
information. Additionally, it includes a simple web dashboard for
insights and visualizations, Pydantic models for data validation, and
unit tests.

### Key Features

-   **Data Ingestion**: Loads equipment inventory from CSV
    (`data/equipment_inventory.csv`) and maintenance logs from JSON
    (`data/maintenance_logs.json`).
-   **Entity Extraction**: Identifies unique equipment types, locations,
    and maintenance types using Pandas and list comprehensions.
-   **REST API**: Endpoints for retrieving equipment, locations,
    maintenance, specific equipment logs, and search functionality.
-   **Data Export**: CSV export endpoints for equipment and maintenance
    data using StreamingResponse.
-   **Dashboard**: Dynamic HTML dashboard at root (`/`) with insights,
    charts (via Matplotlib), tables, and client-side search integration.
-   **Models**: Pydantic models for Equipment, MaintenanceLog, and
    SearchResult to define API response schemas (though not strictly
    enforced in current routes).
-   **Testing**: Pytest-based unit tests for data processing, API
    endpoints, and dashboard generation, including fixtures for mocking
    data.
-   **Entity Relationships**: Builds logs_by_equipment dictionary and
    merges data in dashboard for relationships between equipment,
    maintenance, and locations.

### Design Decisions

-   **Framework**: FastAPI chosen for automatic API documentation
    (Swagger/ReDoc), type hints, and ease of routing.
-   **Data Handling**: Pandas for equipment data (CSV) due to tabular
    nature; list of dicts for maintenance (JSON). In-memory DataStore
    class for simplicity, loaded at startup.
-   **Search**: Simple string matching across fields in
    DataStore.search(); supports equipment and maintenance.
-   **Dashboard**: Separated into dashboard.py for cleanliness; uses
    Matplotlib for charts (base64-encoded PNGs), Pandas for analysis,
    and inline JavaScript for API-based search.
-   **Testing**: Mocking with monkeypatch for isolation; tests cover
    loading, extraction, API responses, and dashboard rendering/errors.
-   **Models**: Pydantic for potential response modeling, though current
    API returns dicts/lists directly.
-   **Error Handling**: ValueErrors for data issues, HTTPExceptions for
    API errors; dashboard catches and renders friendly error pages.
-   **Bonus Features**: Includes unit tests, API docs, entity
    relationships, data export, and search.

### Assumptions

-   Data files are in `data/` directory and match sample formats (e.g.,
    specific columns in CSV, keys in JSON).
-   No persistent storage needed; data reloaded on app restart.
-   Dashboard for consistent age/overdue calculations.
-   Minimal dependencies; no internet-required operations.
-   Tests assume sample data sizes (e.g., 10 equipment, 7 maintenance).
-   Dashboard assumes browser support for JavaScript fetch and CSS
    flexbox.

### Dashboard Analysis Explanation

The dashboard (generate_dashboard_html in dashboard.py) provides visual
and analytical insights: - **Computations**: Uses Pandas to calculate
averages (e.g., equipment age via date diffs), aggregates (e.g., costs
by location/type via groupby/merge), counts (value_counts), and filters
(e.g., overdue via boolean masking). - **Visuals**: Matplotlib pies/bars
for distributions (status, types, costs, counts); charts skipped if
empty data. - **Insights**: Derived metrics like total/avg costs,
oldest/most expensive items (idxmax); relationships via merged
DataFrames. - **Recommendations**: Dynamic UL with inserted stats (e.g.,
% active, overdue count) for operational advice. - **Interactivity**: JS
fetch to /api/search for real-time results display. - **Errors**:
Catches ValueError (empty/invalid data), KeyError (missing fields),
renders error HTML.

## Setup Instructions

### Prerequisites

-   Python 3.8+
-   Virtual environment (venv already exists)

### Installation

1.  Navigate to project root.
2.  Activate venv:

``` bash
source venv/bin/activate  # Unix/Mac
venv\Scripts\activate     # Windows
```

3.  Install dependencies:

``` bash
pip install -r requirements.txt
```

### Running the App

``` bash
uvicorn main:app --reload
```

-   Dashboard: http://localhost:8000/
-   API Docs: http://localhost:8000/docs

### Running Tests

``` bash
pytest
```

## API Endpoints

-   GET /api/equipment: All equipment.
-   GET /api/locations: Unique locations.
-   GET /api/maintenance: All maintenance.
-   GET /api/equipment/{id}/logs: Logs for equipment_id.
-   GET /api/search?query=...: Search results.
-   GET /api/equipment/csv: Export equipment CSV.
-   GET /api/maintenance/csv: Export maintenance CSV.

## Folder Structure

-   data/: Sample CSV/JSON.
-   src/: api.py, dashboard.py, data_processor.py, models.py.
-   tests/: test_api.py, test_dashboard.py, test_data_processor.py.
-   main.py: App entry.

## Improvements

-   Enforce Pydantic models in API responses.
-   Add file upload endpoint.
-   Database integration for scalability.

------------------------------------------------------------------------

Created by Akash Chandra Baidya
