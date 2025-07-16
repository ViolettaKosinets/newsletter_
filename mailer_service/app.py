from fastapi import FastAPI
from core.views.execute_log import router as execute_log_router

app = FastAPI()

app.include_router(execute_log_router, prefix="/api")
