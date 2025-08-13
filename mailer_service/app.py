from fastapi import FastAPI
from core.views.execute_log import router as execute_log_router
from core.views.redis_test import router as redis_test_router
from core.views.scheduler_test import router as scheduler_test_router
from core.views.send_verification_email import router as send_verification_email_router
from core.config.lifespan import lifespan
from core.config import Settings


app = FastAPI(lifespan=lifespan, title=Settings.project_name)
app.include_router(execute_log_router, prefix="/api")
app.include_router(send_verification_email_router)
app.include_router(redis_test_router)
app.include_router(scheduler_test_router)
