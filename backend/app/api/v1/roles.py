from uuid import UUID
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from backend.app.database.session import get_db
from backend.app.models.role import Role
from backend.app.models.user import UserRole
from backend.app.schemas.role import RoleResponse, RoleCreate, RoleUpdate
from backend.app.auth.deps import get_current_user
from backend.app.auth.rbac import require_roles

router = APIRouter()

admin_only = Depends(require_roles(UserRole.ADMIN))

@router.get("/", response_model=List[RoleResponse], dependencies=[admin_only])
async def get_roles(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Role))
    roles = result.scalars().all()
    return roles

@router.get("/{role_id}", response_model=RoleResponse, dependencies=[admin_only])
async def get_role(role_id: UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Role).where(Role.id == role_id))
    role = result.scalars().first()
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")
    return role

@router.post("/", response_model=RoleResponse, dependencies=[admin_only])
async def create_role(role_in: RoleCreate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Role).where(Role.name == role_in.name))
    if result.scalars().first():
        raise HTTPException(status_code=400, detail="Role name already exists")
        
    role = Role(**role_in.model_dump())
    db.add(role)
    await db.commit()
    await db.refresh(role)
    return role

@router.put("/{role_id}", response_model=RoleResponse, dependencies=[admin_only])
async def update_role(role_id: UUID, role_in: RoleUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Role).where(Role.id == role_id))
    role = result.scalars().first()
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")
        
    update_data = role_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(role, field, value)
        
    await db.commit()
    await db.refresh(role)
    return role
