import csv
import io
from typing import List, Optional
from uuid import UUID
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, status, HTTPException, UploadFile, File, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import or_, func, and_

from backend.app.database.session import get_db
from backend.app.models.audience import Audience, AudienceSegment, segment_audiences
from backend.app.models.user import User, UserRole
from backend.app.schemas.audience import (
    AudienceCreate,
    AudienceUpdate,
    AudienceResponse,
    AudienceImportSummary,
    SegmentCreate,
    SegmentUpdate,
    SegmentResponse,
    SegmentPreviewRequest,
    SegmentPreviewResponse,
    SegmentCriteriaFilter
)
from backend.app.auth.deps import get_current_user
from backend.app.auth.rbac import require_permissions, Permission

router = APIRouter()

# Helper for Dynamic Segmentation SQL Queries
def build_segmentation_query(criteria: SegmentCriteriaFilter):
    stmt = select(Audience)
    conditions = []

    if criteria.min_age is not None:
        conditions.append(Audience.age >= criteria.min_age)
    if criteria.max_age is not None:
        conditions.append(Audience.age <= criteria.max_age)
    if criteria.genders:
        conditions.append(Audience.gender.in_(criteria.genders))
    if criteria.occupations:
        conditions.append(Audience.occupation.in_(criteria.occupations))
    if criteria.educations:
        conditions.append(Audience.education.in_(criteria.educations))
    if criteria.countries:
        conditions.append(Audience.country.in_(criteria.countries))
    if criteria.states:
        conditions.append(Audience.state.in_(criteria.states))
    if criteria.districts:
        conditions.append(Audience.district.in_(criteria.districts))
    if criteria.cities:
        conditions.append(Audience.city.in_(criteria.cities))
    if criteria.languages:
        conditions.append(Audience.preferred_language.in_(criteria.languages))
    if criteria.departments:
        conditions.append(Audience.department.in_(criteria.departments))
    if criteria.channels:
        conditions.append(Audience.preferred_channel.in_(criteria.channels))
    if criteria.min_engagement_score is not None:
        conditions.append(Audience.engagement_score >= criteria.min_engagement_score)
    if criteria.max_engagement_score is not None:
        conditions.append(Audience.engagement_score <= criteria.max_engagement_score)
    if criteria.search_query:
        term = f"%{criteria.search_query}%"
        conditions.append(
            or_(
                Audience.full_name.ilike(term),
                Audience.email.ilike(term),
                Audience.phone_number.ilike(term),
                Audience.city.ilike(term)
            )
        )

    if conditions:
        if criteria.logic_operator == "OR":
            stmt = stmt.where(or_(*conditions))
        else:
            stmt = stmt.where(and_(*conditions))

    return stmt


# --- AUDIENCE DIRECTORY ENDPOINTS ---

@router.post("", response_model=AudienceResponse, status_code=status.HTTP_201_CREATED)
async def create_audience(
    audience_in: AudienceCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.VIEW_AUDIENCE))
):
    """Create a single audience profile."""
    new_aud = Audience(
        full_name=audience_in.full_name,
        first_name=audience_in.first_name,
        last_name=audience_in.last_name,
        email=audience_in.email,
        phone_number=audience_in.phone_number,
        gender=audience_in.gender,
        age=audience_in.age,
        date_of_birth=audience_in.date_of_birth,
        occupation=audience_in.occupation,
        education=audience_in.education,
        country=audience_in.country or "India",
        state=audience_in.state,
        district=audience_in.district,
        city=audience_in.city,
        pincode=audience_in.pincode,
        preferred_language=audience_in.preferred_language or "en",
        organization_id=audience_in.organization_id,
        department=audience_in.department,
        team=audience_in.team,
        preferred_channel=audience_in.preferred_channel or "SMS",
        engagement_score=audience_in.engagement_score or 0.0
    )
    db.add(new_aud)
    await db.commit()
    await db.refresh(new_aud)
    return new_aud

@router.get("", response_model=List[AudienceResponse])
async def list_audiences(
    skip: int = 0,
    limit: int = 50,
    search: Optional[str] = None,
    language: Optional[str] = None,
    channel: Optional[str] = None,
    state: Optional[str] = None,
    sort_by: Optional[str] = "created_at",
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.VIEW_AUDIENCE))
):
    """List target audience profiles with search, filter, sorting, and pagination."""
    stmt = select(Audience)
    if search:
        term = f"%{search}%"
        stmt = stmt.where(
            or_(
                Audience.full_name.ilike(term),
                Audience.email.ilike(term),
                Audience.phone_number.ilike(term),
                Audience.city.ilike(term)
            )
        )
    if language:
        stmt = stmt.where(Audience.preferred_language == language)
    if channel:
        stmt = stmt.where(Audience.preferred_channel == channel)
    if state:
        stmt = stmt.where(Audience.state.ilike(f"%{state}%"))

    if sort_by == "full_name":
        stmt = stmt.order_by(Audience.full_name.asc())
    elif sort_by == "engagement_score":
        stmt = stmt.order_by(Audience.engagement_score.desc())
    else:
        stmt = stmt.order_by(Audience.created_at.desc())

    stmt = stmt.offset(skip).limit(limit)
    res = await db.execute(stmt)
    return res.scalars().all()

@router.get("/{audience_id}", response_model=AudienceResponse)
async def get_audience(
    audience_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.VIEW_AUDIENCE))
):
    """Get single audience profile details."""
    stmt = select(Audience).where(Audience.id == audience_id)
    res = await db.execute(stmt)
    aud = res.scalars().first()
    if not aud:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Audience profile not found.")
    return aud

@router.put("/{audience_id}", response_model=AudienceResponse)
async def update_audience(
    audience_id: UUID,
    audience_in: AudienceUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.VIEW_AUDIENCE))
):
    """Update an existing audience profile."""
    stmt = select(Audience).where(Audience.id == audience_id)
    res = await db.execute(stmt)
    aud = res.scalars().first()
    if not aud:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Audience profile not found.")

    update_data = audience_in.model_dump(exclude_unset=True)
    for field, val in update_data.items():
        setattr(aud, field, val)

    await db.commit()
    await db.refresh(aud)
    return aud

@router.delete("/{audience_id}", status_code=status.HTTP_200_OK)
async def delete_audience(
    audience_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.VIEW_AUDIENCE))
):
    """Delete an audience profile."""
    stmt = select(Audience).where(Audience.id == audience_id)
    res = await db.execute(stmt)
    aud = res.scalars().first()
    if not aud:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Audience profile not found.")

    await db.delete(aud)
    await db.commit()
    return {"message": "Audience profile deleted successfully."}

@router.post("/import", response_model=AudienceImportSummary)
async def import_audiences(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.VIEW_AUDIENCE))
):
    """Bulk import audiences from CSV or Excel file with duplicate detection and summary."""
    contents = await file.read()
    decoded = contents.decode("utf-8-sig", errors="ignore")
    reader = csv.DictReader(io.StringIO(decoded))

    total = 0
    imported = 0
    updated = 0
    duplicates = 0
    failed = 0
    errors = []

    for row in reader:
        total += 1
        full_name = row.get("full_name") or row.get("Name") or row.get("First Name", "") + " " + row.get("Last Name", "")
        full_name = full_name.strip()
        email = (row.get("email") or row.get("Email") or "").strip() or None
        phone = (row.get("phone") or row.get("phone_number") or row.get("Phone") or "").strip() or None

        if not full_name:
            failed += 1
            errors.append(f"Row {total}: Name is required")
            continue

        # Duplicate check by email or phone
        existing = None
        if email or phone:
            conds = []
            if email: conds.append(Audience.email == email)
            if phone: conds.append(Audience.phone_number == phone)
            stmt = select(Audience).where(or_(*conds))
            res = await db.execute(stmt)
            existing = res.scalars().first()

        if existing:
            duplicates += 1
            # Update existing
            existing.full_name = full_name
            if row.get("gender"): existing.gender = row.get("gender")
            if row.get("state"): existing.state = row.get("state")
            if row.get("city"): existing.city = row.get("city")
            if row.get("preferred_language"): existing.preferred_language = row.get("preferred_language")
            updated += 1
        else:
            new_aud = Audience(
                full_name=full_name,
                first_name=row.get("first_name"),
                last_name=row.get("last_name"),
                email=email,
                phone_number=phone,
                gender=row.get("gender"),
                age=int(row.get("age")) if row.get("age") and row.get("age").isdigit() else None,
                occupation=row.get("occupation"),
                education=row.get("education"),
                country=row.get("country") or "India",
                state=row.get("state"),
                district=row.get("district"),
                city=row.get("city"),
                pincode=row.get("pincode"),
                preferred_language=row.get("preferred_language") or "en",
                department=row.get("department") or "Public Awareness",
                preferred_channel=row.get("preferred_channel") or "SMS",
                engagement_score=float(row.get("engagement_score")) if row.get("engagement_score") else 75.0
            )
            db.add(new_aud)
            imported += 1

    await db.commit()
    return AudienceImportSummary(
        total_processed=total,
        imported_count=imported,
        updated_count=updated,
        duplicate_count=duplicates,
        failed_count=failed,
        errors=errors[:10]
    )


# --- SEGMENTATION ENGINE ENDPOINTS ---

@router.post("/segments/preview", response_model=SegmentPreviewResponse)
async def preview_segment(
    body: SegmentPreviewRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.VIEW_AUDIENCE))
):
    """Evaluate multi-attribute segmentation criteria dynamically and return matching audience count & sample profiles."""
    stmt = build_segmentation_query(body.criteria)
    res = await db.execute(stmt)
    matches = res.scalars().all()
    total_matches = len(matches)

    # Calculate total database population for reach percentage
    total_count_res = await db.execute(select(func.count(Audience.id)))
    total_pop = total_count_res.scalar() or 1
    reach_pct = round((total_matches / total_pop) * 100, 2)

    return SegmentPreviewResponse(
        matching_count=total_matches,
        estimated_reach_percentage=reach_pct,
        sample_audiences=matches[:10]
    )

@router.post("/segments", response_model=SegmentResponse, status_code=status.HTTP_201_CREATED)
async def create_segment(
    segment_in: SegmentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.VIEW_AUDIENCE))
):
    """Save a reusable target audience segment."""
    new_seg = AudienceSegment(
        name=segment_in.name,
        description=segment_in.description,
        criteria=segment_in.criteria,
        organization_id=segment_in.organization_id,
        created_by_id=current_user.id
    )
    db.add(new_seg)
    await db.commit()
    await db.refresh(new_seg)
    return new_seg

@router.get("/segments", response_model=List[SegmentResponse])
async def list_segments(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.VIEW_AUDIENCE))
):
    """List saved audience segments."""
    stmt = select(AudienceSegment)
    res = await db.execute(stmt)
    return res.scalars().all()

@router.get("/segments/{segment_id}", response_model=SegmentResponse)
async def get_segment(
    segment_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.VIEW_AUDIENCE))
):
    """Get details of a specific saved segment."""
    stmt = select(AudienceSegment).where(AudienceSegment.id == segment_id)
    res = await db.execute(stmt)
    seg = res.scalars().first()
    if not seg:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Audience segment not found.")
    return seg

@router.put("/segments/{segment_id}", response_model=SegmentResponse)
async def update_segment(
    segment_id: UUID,
    segment_in: SegmentUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.VIEW_AUDIENCE))
):
    """Update a saved segment criteria or name."""
    stmt = select(AudienceSegment).where(AudienceSegment.id == segment_id)
    res = await db.execute(stmt)
    seg = res.scalars().first()
    if not seg:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Audience segment not found.")

    update_data = segment_in.model_dump(exclude_unset=True)
    for field, val in update_data.items():
        setattr(seg, field, val)

    await db.commit()
    await db.refresh(seg)
    return seg

@router.delete("/segments/{segment_id}", status_code=status.HTTP_200_OK)
async def delete_segment(
    segment_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.VIEW_AUDIENCE))
):
    """Delete a saved segment."""
    stmt = select(AudienceSegment).where(AudienceSegment.id == segment_id)
    res = await db.execute(stmt)
    seg = res.scalars().first()
    if not seg:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Audience segment not found.")

    await db.delete(seg)
    await db.commit()
    return {"message": "Audience segment deleted successfully."}
