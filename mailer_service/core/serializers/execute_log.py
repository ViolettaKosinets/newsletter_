from pydantic import BaseModel
from datetime import datetime


class ExecuteLogBase(BaseModel):
    id: int
    execute_at: datetime
    updated_at: datetime
    emails_sent: int


class ExecuteLogOut(ExecuteLogBase):
    class Config:
        orm_mode = True


class ExecuteLogUpdate(BaseModel):
    emails_sent: int
