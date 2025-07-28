from fastapi import FastAPI
from core.views.execute_log import router as execute_log_router
from core.views.redis_test import router as redis_test_router
from core.config.lifespan import lifespan


app = FastAPI(lifespan=lifespan)
app.include_router(execute_log_router, prefix="/api")
app.include_router(redis_test_router)
