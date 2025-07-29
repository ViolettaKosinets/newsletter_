from fastapi import FastAPI
from core.views.execute_log import router as execute_log_router
from core.views.redis_test import router as redis_test_router
from core.views.scheduler_test import router as scheduler_test_router
from core.config.lifespan import lifespan
from core.config import Settings
from core.config.log import logger
from core.scheduler.scheduler import init_scheduler 


app = FastAPI(lifespan=lifespan, title=Settings.project_name)
app.include_router(execute_log_router, prefix="/api")
app.include_router(redis_test_router)
app.include_router(scheduler_test_router)


@app.on_event("startup")
async def startup_event():
    """Initialize app"""
    try:
        app.scheduler = init_scheduler
        logger.info("Application started successfully")
    except Exception as e:
        logger.info(f"Failed to start application: {str(e)}")
        raise
