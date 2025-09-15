# main.py (updated)
"""
FastAPI application entry point.

This module contains the main FastAPI application instance with basic configuration.
"""

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from src.api import router
from src.dashboard import generate_dashboard_html

# Create FastAPI instance with metadata
app = FastAPI(
    title="Technical Interview API",
    description="API for utility infrastructure knowledge extraction",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.include_router(router)

@app.get("/", response_class=HTMLResponse)
def root():
    return generate_dashboard_html()

if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info",
    )