"""
Logs API endpoints
"""

from fastapi import APIRouter, HTTPException, Query
from typing import List, Dict, Optional
import logging
from pathlib import Path
from datetime import datetime

logger = logging.getLogger(__name__)

router = APIRouter()

LOG_DIR = Path("logs")


@router.get("/")
async def get_logs(
    type: str = Query("system", description="Log type: system, browser, adb, error"),
    limit: int = Query(100, description="Number of log entries to return"),
    offset: int = Query(0, description="Offset for pagination")
):
    """Get logs"""
    try:
        log_file_map = {
            "system": "system.log",
            "browser": "browser.log",
            "adb": "adb.log",
            "error": "error.log"
        }
        
        log_file = LOG_DIR / log_file_map.get(type, "system.log")
        
        if not log_file.exists():
            return {"logs": [], "count": 0}
        
        logs = []
        try:
            with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
                # Get last N lines
                lines = lines[-limit-offset:limit] if offset > 0 else lines[-limit:]
                
                for line in lines:
                    line = line.strip()
                    if not line:
                        continue
                    
                    # Parse log line (format: timestamp - logger - level - message)
                    parts = line.split(' - ', 3)
                    if len(parts) >= 4:
                        logs.append({
                            "timestamp": parts[0],
                            "logger": parts[1],
                            "level": parts[2],
                            "message": parts[3]
                        })
                    else:
                        logs.append({
                            "timestamp": datetime.now().isoformat(),
                            "level": "INFO",
                            "message": line
                        })
        except Exception as e:
            logger.error(f"Error reading log file: {e}")
        
        return {"logs": logs, "count": len(logs), "type": type}
    except Exception as e:
        logger.error(f"Error getting logs: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/live")
async def get_live_logs(
    type: str = Query("system", description="Log type"),
    limit: int = Query(10, description="Number of recent log entries")
):
    """Get recent logs for live viewing"""
    try:
        log_file_map = {
            "system": "system.log",
            "browser": "browser.log",
            "adb": "adb.log",
            "error": "error.log"
        }
        
        log_file = LOG_DIR / log_file_map.get(type, "system.log")
        
        if not log_file.exists():
            return {"logs": [], "count": 0}
        
        logs = []
        try:
            with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
                lines = lines[-limit:]
                
                for line in lines:
                    line = line.strip()
                    if not line:
                        continue
                    
                    parts = line.split(' - ', 3)
                    if len(parts) >= 4:
                        logs.append({
                            "timestamp": parts[0],
                            "logger": parts[1],
                            "level": parts[2],
                            "message": parts[3]
                        })
                    else:
                        logs.append({
                            "timestamp": datetime.now().isoformat(),
                            "level": "INFO",
                            "message": line
                        })
        except Exception as e:
            logger.error(f"Error reading log file: {e}")
        
        return {"logs": logs, "count": len(logs)}
    except Exception as e:
        logger.error(f"Error getting live logs: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/clear")
async def clear_logs(
    type: str = Query("system", description="Log type to clear")
):
    """Clear logs"""
    try:
        log_file_map = {
            "system": "system.log",
            "browser": "browser.log",
            "adb": "adb.log",
            "error": "error.log"
        }
        
        log_file = LOG_DIR / log_file_map.get(type, "system.log")
        
        if log_file.exists():
            # Clear file by opening in write mode
            with open(log_file, 'w') as f:
                f.write("")
        
        return {"success": True, "message": f"Logs cleared for {type}"}
    except Exception as e:
        logger.error(f"Error clearing logs: {e}")
        raise HTTPException(status_code=500, detail=str(e))
