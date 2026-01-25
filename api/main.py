"""
API Main - Backend API (For Web Panel)

FastAPI application for web panel backend.
"""

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import logging

logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Automation Bot API",
    description="Backend API for Automation Bot System",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure properly in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "Automation Bot API", "status": "running"}


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy"}


# Import routers
from api import auth, teams, devices, wallets, control, logs, credentials

app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(teams.router, prefix="/api/teams", tags=["teams"])
app.include_router(devices.router, prefix="/api/devices", tags=["devices"])
app.include_router(wallets.router, prefix="/api/wallets", tags=["wallets"])
app.include_router(control.router, prefix="/api/control", tags=["control"])
app.include_router(logs.router, prefix="/api/logs", tags=["logs"])
app.include_router(credentials.router, prefix="/api/credentials", tags=["credentials"])

# Stats endpoint (for dashboard)
@app.get("/api/stats")
async def get_stats():
    """Get system statistics"""
    from api.control import get_stats as control_stats
    return await control_stats()


if __name__ == "__main__":
    # Initialize core app for database access (if not already initialized)
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).parent.parent))
    from core.app import app as core_app
    if not core_app.initialized:
        core_app.initialize()
    
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
