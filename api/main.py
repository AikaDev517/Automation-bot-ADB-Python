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


# Import routers (will be created in separate files)
# from api import auth, teams, devices, wallets, control, logs
# app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
# app.include_router(teams.router, prefix="/api/teams", tags=["teams"])
# app.include_router(devices.router, prefix="/api/devices", tags=["devices"])
# app.include_router(wallets.router, prefix="/api/wallets", tags=["wallets"])
# app.include_router(control.router, prefix="/api/control", tags=["control"])
# app.include_router(logs.router, prefix="/api/logs", tags=["logs"])


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
