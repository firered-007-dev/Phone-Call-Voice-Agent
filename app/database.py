# app/database.py
import os
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase
from app.config import settings

db_url = settings.DATABASE_URL

# 1. Block empty strings or None values immediately with an explicit explanation
if not db_url or db_url.strip() == "":
    raise ValueError(
        "\n[CRITICAL CONFIGURATION ERROR] DATABASE_URL is missing or empty!\n"
        "-> Check your Railway Service Variables tab.\n"
        "-> Ensure DATABASE_URL is linked via Add Reference: ${{Postgres.DATABASE_URL}}"
    )

# 2. Normalize standard sync schemes into asyncpg drivers smoothly
if db_url.startswith("postgres://"):
    db_url = db_url.replace("postgres://", "postgresql+asyncpg://", 1)
elif db_url.startswith("postgresql://"):
    db_url = db_url.replace("postgresql://", "postgresql+asyncpg://", 1)

# 3. Spin up the asynchronous connection engine safely
engine = create_async_engine(db_url, echo=False, future=True)
AsyncSessionLocal = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)

class Base(DeclarativeBase):
    pass

async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()