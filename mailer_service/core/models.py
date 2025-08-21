from sqlalchemy.orm import Mapped, mapped_column, declarative_base
from sqlalchemy import Integer, DateTime
from datetime import datetime

Base = declarative_base()

class ExecuteLog(Base):
    __tablename__ = "execute_log"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    execute_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.now, nullable=False)
    update_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.now, nullable=False)
    emails_sent: Mapped[int] = mapped_column(Integer, default=0, nullable=False)