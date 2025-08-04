from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete
from core.models import ExecuteLog
from core.serializers.execute_log import ExecuteLogOut, ExecuteLogUpdate
from datetime import datetime
from utils.db_session import get_db


router = APIRouter()


@router.get("/execute_logs", response_model=list[ExecuteLogOut])
async def read_execute_logs(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(ExecuteLog).offset(skip).limit(limit))
    logs = result.scalars().all()
    return logs


@router.get("/execute_logs/{log_id}", response_model=ExecuteLogOut)
async def read_execute_log(log_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(ExecuteLog).where(ExecuteLog.id == log_id))
    log = result.scalar_one_or_none()
    if log is None:
        raise HTTPException(status_code=404, detail="Log not found")
    return log


@router.patch("/execute_logs/{log_id}", response_model=dict)
async def update_execute_log(log_id: int, log_data: ExecuteLogUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        update(ExecuteLog)
        .where(ExecuteLog.id == log_id)
        .values(emails_sent=log_data.emails_sent, updated_at=datetime.now())
    )
    await db.commit()
    if not result.rowcount:
        raise HTTPException(status_code=404, detail="Log not found")
    return {"detail": f"Log {log_id} updated"}


@router.delete("/execute_logs/{log_id}", response_model=dict)
async def delete_execute_log(log_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(delete(ExecuteLog).where(ExecuteLog.id == log_id))
    await db.commit()
    if not result.rowcount:
        raise HTTPException(status_code=404, detail="Log not found")
    return {"detail": f"Log {log_id} deleted"}
