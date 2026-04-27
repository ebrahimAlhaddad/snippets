from fastapi import APIRouter
from app.settings import settings

router = APIRouter(tags=["health"])

@router.get("/")
async def health_check():
    """Basic health check endpoint.
    
    Returns a simple status message indicating the server is running.
    Used for basic service availability checks.
    """
    return {"status": "Server is running"}

@router.get("/health")
async def health_check():
    """Detailed health check endpoint.
    
    Returns a simple status message indicating the server is running.
    Used for more detailed service health monitoring.
    """
    return {"status": "Server is running"}