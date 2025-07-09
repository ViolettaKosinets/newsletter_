import os
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from fastapi import FastAPI

app = FastAPI()

DATABASE_URL = os.getenv('DATABASE_URL')

engine = create_async_engine(DATABASE_URL, echo=True)

async_session = sessionmaker(
    engine, 
    class_=AsyncSession, 
    expire_on_commit=False
)


async def get_db():
    async with async_session() as session:
        yield session


@app.get("/")
async def read_root():
    return {"message": "Mailer Service"}


# @app.get("/test_db")
# async def test_db(db: AsyncSession = Depends(get_db)):
#     result = await db.execute(text("SELECT NOW()"))
#     current_time = result.scalar_one()
#     return {"status": "ok", "result": current_time}
    