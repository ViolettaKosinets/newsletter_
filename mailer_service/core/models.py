from sqlalchemy.orm import Mapped, mapped_column, declarative_base
from datetime import datetime

Base = declarative_base()

class ExecuteLog(Base):
    __tablename__ = "execute_log"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    execute_time: Mapped[datetime] = mapped_column(default=datetime.now)
    emails_sent: Mapped[int] = mapped_column(default=0)