from contextlib import asynccontextmanager
from asgi_correlation_id.middleware import CorrelationIdMiddleware
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import inspect
from app.settings import settings
from app.logger import logger
from app.external.postgres import postgres_service
from app.external.claude import claude_service
from app.external.cognito import cognito_service
from app.external.dynamo import dynamo_service
from app.external.redis import redis_service
from app.routers import (
    health,
    code_history,
    ai
)

# Initialize all external services
EXTERNAL_SERVICES = {
    'postgres': postgres_service,
    'claude': claude_service,
    'cognito': cognito_service,
    'dynamo': dynamo_service,
    'redis': redis_service
}

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan manager for FastAPI application."""
    # Startup
    logger.info("Starting up application...")
    
    # Initialize all external services
    for service_name, service in EXTERNAL_SERVICES.items():
        logger.info(f"Initializing {service_name} service...")
        await service.startup()
        await service.sanity_check()
        logger.info(f"{service_name} service initialized successfully")
    
    logger.info("All services initialized successfully")
    
    yield
    
    # Shutdown
    logger.info("Shutting down application...")
    for service_name, service in EXTERNAL_SERVICES.items():
        logger.info(f"Shutting down {service_name} service...")
        await service.shutdown()
        logger.info(f"{service_name} service shut down successfully")

app = FastAPI(
    title=settings.PROJECT_NAME,
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
### implementation sanitized for privacy ###

)
app.add_middleware(CorrelationIdMiddleware)

# Include routers
app.include_router(health.router)
### implementation sanitized for privacy ###



if __name__ == "__main__":
    uvicorn.run("app.main:app", host=settings.BACKEND_HOST, port=settings.BACKEND_PORT, reload=True)
