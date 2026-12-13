from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from backend.app.config.settings import settings
from backend.app.api.router import api_router
from backend.app.utils.redis_client import redis_client
from backend.app.utils.logger import logger
from backend.app.database.session import engine
from backend.app.database.base import Base
import asyncio
from backend.app.worker_tasks import _check_scheduled_campaigns_async

async def schedule_poller():
    while True:
        await asyncio.sleep(15)
        try:
            await _check_scheduled_campaigns_async()
        except Exception as e:
            logger.error(f"Schedule poller error: {e}")

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Initializing AI Multilingual Mass Communication Platform Service...")
    
    # Auto-create database tables on startup
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("Database schemas verified & auto-initialized successfully.")
    except Exception as e:
        logger.warning(f"Database schema initialization warning: {e}")

    # Verify & Log Email Configuration Status
    logger.info(settings.get_brevo_log_summary())
    logger.info(settings.get_smtp_log_summary())

    try:
        await redis_client.init_redis()
    except Exception as e:
        logger.warning(f"Redis initialization warning (falling back if offline): {e}")

    # Start Ngrok if token is provided
    if settings.NGROK_TOKEN:
        try:
            from pyngrok import ngrok
            ngrok.set_auth_token(settings.NGROK_TOKEN)
            
            # Use the frontend URL as domain if it's an ngrok domain
            import urllib.parse
            parsed_url = urllib.parse.urlparse(settings.FRONTEND_URL)
            domain = parsed_url.hostname if "ngrok" in settings.FRONTEND_URL else None
            
            if domain:
                tunnel = ngrok.connect(settings.PORT, domain=domain)
                logger.info(f"Ngrok Tunnel active at: {tunnel.public_url}")
            else:
                tunnel = ngrok.connect(settings.PORT)
                logger.info(f"Ngrok Tunnel active at: {tunnel.public_url}")
        except ImportError:
            logger.warning("pyngrok not installed. Run: pip install pyngrok")
        except Exception as e:
            logger.error(f"Failed to start ngrok: {e}")

    # Start the async campaign scheduler poller
    poller_task = asyncio.create_task(schedule_poller())

    yield
    
    poller_task.cancel()

    logger.info("Shutting down AI Multilingual Mass Communication Service...")
    await redis_client.close()

app = FastAPI(
    title=settings.APP_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS Configuration
origins = [
    "http://localhost:3000",
    "http://localhost:5173",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:5173",
    settings.FRONTEND_URL
]

# Ensure we don't have duplicates
origins = list(set(origins))

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API V1 Router
app.include_router(api_router, prefix=settings.API_V1_STR)

@app.get("/health", tags=["System Health"])
async def health_check():
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": "1.0.0",
        "environment": settings.APP_ENV
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.app.main:app", host="0.0.0.0", port=settings.PORT, reload=True)

# Force reload for updated .env variables
