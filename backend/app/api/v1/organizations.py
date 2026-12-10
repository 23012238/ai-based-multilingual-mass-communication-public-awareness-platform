from uuid import UUID
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from backend.app.database.session import get_db
from backend.app.models.organization import Organization
from backend.app.models.user import UserRole
from backend.app.schemas.organization import OrganizationResponse, OrganizationCreate, OrganizationUpdate
from backend.app.auth.deps import get_current_user
from backend.app.auth.rbac import require_roles

router = APIRouter()

admin_only = Depends(require_roles(UserRole.ADMIN))

@router.get("/", response_model=List[OrganizationResponse], dependencies=[admin_only])
async def get_organizations(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Organization))
    return result.scalars().all()

@router.get("/{org_id}", response_model=OrganizationResponse, dependencies=[admin_only])
async def get_organization(org_id: UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Organization).where(Organization.id == org_id))
    org = result.scalars().first()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    return org

@router.post("/", response_model=OrganizationResponse, dependencies=[admin_only])
async def create_organization(org_in: OrganizationCreate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Organization).where((Organization.name == org_in.name) | (Organization.code == org_in.code)))
    if result.scalars().first():
        raise HTTPException(status_code=400, detail="Organization name or code already exists")
        
    org = Organization(**org_in.model_dump())
    db.add(org)
    await db.commit()
    await db.refresh(org)
    return org

@router.put("/{org_id}", response_model=OrganizationResponse, dependencies=[admin_only])
async def update_organization(org_id: UUID, org_in: OrganizationUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Organization).where(Organization.id == org_id))
    org = result.scalars().first()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
        
    update_data = org_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(org, field, value)
        
    await db.commit()
    await db.refresh(org)
    return org
