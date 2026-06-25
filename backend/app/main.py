import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.api.endpoints import analyze, wrapper, history
from app.database.base_class import Base
from app.database.session import engine

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Developer tool that parses API docs and generates client wrappers.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify the actual frontend origin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def on_startup():
    """Create database tables on startup if they don't exist."""
    logger.info("Initializing database tables...")
    try:
        async with engine.begin() as conn:
            # We import all models to ensure they are registered on the Base metadata
            from app.models.database import APIDocumentation, Endpoint, SDKRecommendation, GeneratedWrapper
            await conn.run_sync(Base.metadata.create_all)
        logger.info("Database tables initialized successfully.")
    except Exception as e:
        logger.error(f"Error creating database tables at startup: {e}", exc_info=True)


# Register routes at root level as per user specification
app.include_router(analyze.router, prefix="/analyze", tags=["Analysis"])
app.include_router(wrapper.router, prefix="", tags=["Wrappers"])
app.include_router(history.router, prefix="/history", tags=["History"])

# Register routes under /api prefix for standard FastAPI conventions
app.include_router(analyze.router, prefix=f"{settings.API_V1_STR}/analyze", tags=["Analysis (V1)"])
app.include_router(wrapper.router, prefix=settings.API_V1_STR, tags=["Wrappers (V1)"])
app.include_router(history.router, prefix=f"{settings.API_V1_STR}/history", tags=["History (V1)"])


@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "healthy", "project": settings.PROJECT_NAME}
