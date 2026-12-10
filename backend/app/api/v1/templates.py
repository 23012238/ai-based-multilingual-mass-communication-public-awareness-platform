import re
from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import or_

from backend.app.database.session import get_db
from backend.app.models.template import Template
from backend.app.models.user import User
from backend.app.schemas.template import (
    TemplateCreate,
    TemplateUpdate,
    TemplateResponse,
    TemplatePreviewRequest,
    TemplatePreviewResponse
)
from backend.app.auth.deps import get_current_user
from backend.app.auth.rbac import require_permissions, Permission

router = APIRouter()

@router.post("", response_model=TemplateResponse, status_code=status.HTTP_201_CREATED)
async def create_template(
    template_in: TemplateCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.CREATE_CAMPAIGN))
):
    """Create a new reusable message template (Email, SMS, WhatsApp, Voice)."""
    # Extract variables formatted as {{var_name}}
    found_vars = list(set(re.findall(r"\{\{\s*([a-zA-Z0-9_]+)\s*\}\}", template_in.content)))

    new_tpl = Template(
        name=template_in.name,
        category=template_in.category or "Public Awareness",
        channel=template_in.channel or "Email",
        body_content=template_in.content,
        variables=found_vars,
        source_language=template_in.language or "en",
        is_active=template_in.is_active if template_in.is_active is not None else True,
        organization_id=template_in.organization_id,
        created_by_id=current_user.id
    )
    db.add(new_tpl)
    await db.commit()
    await db.refresh(new_tpl)
    return new_tpl

@router.get("", response_model=List[TemplateResponse])
async def list_templates(
    channel: Optional[str] = None,
    category: Optional[str] = None,
    search: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.VIEW_CAMPAIGN))
):
    """List message templates with channel, category, and search filter."""
    stmt = select(Template)
    if channel:
        stmt = stmt.where(Template.channel.ilike(f"%{channel}%"))
    if category:
        stmt = stmt.where(Template.category.ilike(f"%{category}%"))
    if search:
        term = f"%{search}%"
        stmt = stmt.where(or_(Template.name.ilike(term), Template.content.ilike(term)))

    res = await db.execute(stmt)
    return res.scalars().all()

@router.get("/{template_id}", response_model=TemplateResponse)
async def get_template(
    template_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.VIEW_CAMPAIGN))
):
    """Get detailed template information."""
    stmt = select(Template).where(Template.id == template_id)
    res = await db.execute(stmt)
    tpl = res.scalars().first()
    if not tpl:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Template not found.")
    return tpl

@router.put("/{template_id}", response_model=TemplateResponse)
async def update_template(
    template_id: UUID,
    template_in: TemplateUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.UPDATE_CAMPAIGN))
):
    """Update a reusable template."""
    stmt = select(Template).where(Template.id == template_id)
    res = await db.execute(stmt)
    tpl = res.scalars().first()
    if not tpl:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Template not found.")

    update_data = template_in.model_dump(exclude_unset=True)
    if "content" in update_data:
        found_vars = list(set(re.findall(r"\{\{\s*([a-zA-Z0-9_]+)\s*\}\}", update_data["content"])))
        update_data["variables"] = found_vars

    for field, val in update_data.items():
        setattr(tpl, field, val)

    await db.commit()
    await db.refresh(tpl)
    return tpl

@router.delete("/{template_id}", status_code=status.HTTP_200_OK)
async def delete_template(
    template_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.DELETE_CAMPAIGN))
):
    """Delete a template."""
    stmt = select(Template).where(Template.id == template_id)
    res = await db.execute(stmt)
    tpl = res.scalars().first()
    if not tpl:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Template not found.")

    await db.delete(tpl)
    await db.commit()
    return {"message": "Template deleted successfully."}

@router.post("/{template_id}/preview", response_model=TemplatePreviewResponse)
async def preview_template(
    template_id: UUID,
    body: TemplatePreviewRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.VIEW_CAMPAIGN))
):
    """Render template with sample variable substitution values."""
    stmt = select(Template).where(Template.id == template_id)
    res = await db.execute(stmt)
    tpl = res.scalars().first()
    if not tpl:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Template not found.")

    rendered = tpl.content
    missing = []
    for var in (tpl.variables or []):
        if var in body.sample_data:
            rendered = rendered.replace(f"{{{{{var}}}}}", str(body.sample_data[var]))
            rendered = rendered.replace(f"{{{{ {var} }}}}", str(body.sample_data[var]))
        else:
            missing.append(var)

    return TemplatePreviewResponse(
        template_id=tpl.id,
        channel=tpl.channel,
        original_content=tpl.content,
        rendered_content=rendered,
        missing_variables=missing
    )
