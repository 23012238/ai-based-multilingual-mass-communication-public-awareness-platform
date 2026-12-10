from fastapi import APIRouter, Depends, HTTPException, status
from backend.app.schemas.campaign import TranslationPreviewRequest, TranslationPreviewResponse
from backend.app.schemas.ai import AIGenerationRequest, AIGenerationResponse, AITranslationRequest, AITranslationResponse, AIPersonalizeRequest, AIPersonalizeResponse, AIComplianceRequest, AIComplianceResponse
from backend.app.services.ai_stubs import ai_multilingual_manager
from backend.app.services.ai_service import ai_service
from backend.app.services.compliance_service import compliance_service
from backend.app.services.translation_service import translation_service
from backend.app.auth.deps import get_current_user
from backend.app.auth.rbac import require_permissions, Permission
from backend.app.models.user import User
from backend.app.models.campaign import CampaignStatus, ContentReviewStatus
from backend.app.services.campaign_service import CampaignService
from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.database.session import get_db

router = APIRouter()

@router.post("/preview-translation", response_model=TranslationPreviewResponse)
async def preview_multilingual_translation(
    request: TranslationPreviewRequest,
    current_user: User = Depends(require_permissions(Permission.VIEW_CAMPAIGN))
):
    """
    Real AI Multilingual translation preview across target Indic/Global languages.
    Allowed Roles: Admin, Campaign Manager, Communication Team
    """
    from backend.app.services.translation_service import translation_service
    from backend.app.services.ai_stubs import LANGUAGE_MAP

    try:
        translations_dict, fallbacks = await translation_service.translate(
            text=request.text,
            source_lang=request.source_language,
            target_langs=request.target_languages
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

    results = []
    for lang in request.target_languages:
        if lang in translations_dict:
            is_fallback = lang in fallbacks
            results.append({
                "language": lang,
                "language_name": LANGUAGE_MAP.get(lang, lang.upper()),
                "translated_text": translations_dict[lang],
                "confidence_score": 0.95 if not is_fallback else 0.0,
                "provider": "Gemini (Real)" if not is_fallback else "Fallback"
            })
    
    return {
        "source_text": request.text,
        "translations": results
    }

@router.post("/generate-content", response_model=AIGenerationResponse)
async def generate_campaign_content(
    request: AIGenerationRequest,
    current_user: User = Depends(require_permissions(Permission.GENERATE_AI_CONTENT))
):
    """
    Generate professional campaign content using AI (Gemini).
    Allowed Roles: Admin, Campaign Manager, Communication Team
    """
    response = await ai_service.generate_campaign_content(request)
    return response

@router.post("/translate", response_model=AITranslationResponse)
async def translate_campaign_content(
    request: AITranslationRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.GENERATE_AI_CONTENT))
):
    """
    Translates the approved English campaign content to multiple target languages.
    """
    # 1. Verify Campaign Status
    campaign = await CampaignService.get_campaign_by_id(db, request.campaign_id)
    if campaign.review_status != ContentReviewStatus.APPROVED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Content must be APPROVED before translation. Current status: {campaign.review_status}"
        )
    
    # 2. Perform translation
    try:
        translations, fallbacks = await translation_service.translate(
            text=request.content,
            source_lang=request.source_language,
            target_langs=request.target_languages
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    
    # 3. Store translation records
    from backend.app.models.campaign import TranslationRecord, BroadcastMessage
    
    for lang, trans_text in translations.items():
        existing = next((t for t in campaign.translations if t.target_language == lang), None)
        if not existing:
            trans_rec = TranslationRecord(
                campaign_id=campaign.id,
                source_language=request.source_language,
                target_language=lang,
                source_text=request.content,
                translated_text=trans_text,
                ai_provider="FALLBACK" if lang in fallbacks else getattr(translation_service, "provider", "indictrans2"),
                confidence_score="1.0" if lang in fallbacks else "0.95"
            )
            db.add(trans_rec)
            
            for channel in campaign.target_channels:
                broadcast = BroadcastMessage(
                    campaign_id=campaign.id,
                    language_code=lang,
                    original_text=request.content,
                    translated_text=trans_text,
                    channel=channel,
                    delivery_status="QUEUED",
                    sent_count=0
                )
                db.add(broadcast)

    await db.commit()

    return AITranslationResponse(
        source_language=request.source_language,
        translations=translations,
        fallback_languages=fallbacks
    )

@router.post("/personalize", response_model=AIPersonalizeResponse)
async def personalize_campaign_content(
    request: AIPersonalizeRequest,
    current_user: User = Depends(require_permissions(Permission.GENERATE_AI_CONTENT))
):
    """
    Personalize content for a specific audience segment using AI.
    """
    return await ai_service.personalize_campaign_content(request)

@router.post("/compliance-check", response_model=AIComplianceResponse)
async def check_campaign_compliance(
    request: AIComplianceRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions(Permission.GENERATE_AI_CONTENT))
):
    """
    Perform an AI compliance check on approved campaign content.
    """
    campaign = await CampaignService.get_campaign_by_id(db, request.campaign_id)
    
    if not campaign.original_text:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Campaign has no original text to check compliance on."
        )

    # Convert audience array or string representation
    audience = campaign.target_channels[0] if campaign.target_channels else "General Audience"
    # Wait, audience is better derived from category or just pass "General Public". Let's pass the category.
    audience = campaign.category

    result = await compliance_service.run_compliance_check(
        content=campaign.original_text,
        campaign_type=campaign.campaign_type,
        audience=audience
    )

    # Store results in the campaign model
    from datetime import datetime
    campaign.compliance_status = result["status"]
    campaign.compliance_score = result["score"]
    campaign.compliance_issues = result["issues"]
    campaign.compliance_suggestions = result["suggestions"]
    campaign.compliance_checked_at = datetime.utcnow()
    campaign.compliance_checked_by = current_user.id
    
    if result["status"] == "FAIL":
        campaign.status = CampaignStatus.COMPLIANCE_FAILED
        
    await db.commit()

    return AIComplianceResponse(
        campaign_id=campaign.id,
        status=result["status"],
        score=result["score"],
        issues=result["issues"],
        suggestions=result["suggestions"]
    )
