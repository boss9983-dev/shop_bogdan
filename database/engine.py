from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from config import CONFIG
from .models import Base

engine = create_async_engine(f"sqlite+aiosqlite:///{CONFIG.db_path}", echo=False)
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)