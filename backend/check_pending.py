import asyncio
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text

async def check():
    engine = create_async_engine('postgresql+asyncpg://postgres:slnr123xyz@localhost:5432/mass_comm_db')
    async with engine.connect() as conn:
        result = await conn.execute(text("SELECT email, full_name, created_at FROM pending_registrations"))
        rows = result.fetchall()
        print("Pending Registrations in Postgres:")
        for r in rows:
            print(r)

asyncio.run(check())
