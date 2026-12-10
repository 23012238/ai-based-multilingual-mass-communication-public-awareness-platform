import asyncio
import os
import sys

# Add the project root to sys.path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import select, update
from backend.app.database.session import AsyncSessionLocal
from backend.app.models.user import User, UserRole

async def migrate_roles():
    print("Starting Role Migration...")
    async with AsyncSessionLocal() as session:
        # We need to execute raw SQL because the ENUM in sqlalchemy might reject invalid values 
        # but since it's SQLite, string values are often just unchecked or we can use direct update.
        # Let's use direct table update.
        
        # ADMIN mappings
        await session.execute(
            update(User)
            .where(User.role.in_(["SUPER_ADMIN", "ORG_ADMIN", "ADMIN"]))
            .values(role="ADMIN")
        )
        
        # MANAGER mappings
        await session.execute(
            update(User)
            .where(User.role.in_(["CAMPAIGN_MANAGER", "ANALYST"]))
            .values(role="MANAGER")
        )
        
        # CAMPAIGN_PERSON mappings
        await session.execute(
            update(User)
            .where(User.role.in_(["COMMUNICATIONS_TEAM", "COMMUNICATION_TEAM", "OPERATOR"]))
            .values(role="CAMPAIGN_PERSON")
        )

        await session.commit()
        
        # Verify
        result = await session.execute(select(User.email, User.role))
        users = result.all()
        for u in users:
            print(f"User {u.email} -> {u.role}")

    print("Migration Complete.")

if __name__ == "__main__":
    asyncio.run(migrate_roles())
