import sys
import os
import asyncio

# Setup path to import backend modules
sys.path.append(os.path.abspath("."))
from backend.app.database.session import AsyncSessionLocal
from backend.app.models.campaign import Campaign, CampaignStatus
from backend.app.models.communication import CommunicationDelivery
from backend.app.models.feedback import Feedback
from backend.app.utils.tracking import generate_feedback_token
from backend.app.services.channel_service import EmailChannelService
from httpx import AsyncClient
from backend.app.main import app

async def run_e2e():
    async with AsyncSessionLocal() as db:
        import uuid
        from datetime import datetime
        
        c_id = uuid.uuid4()
        c = Campaign(
            id=c_id, 
            name="Dengue Awareness", 
            title="Dengue Awareness Title", 
            target_languages=["en"], 
            target_channels=["EMAIL"],
            status=CampaignStatus.ACTIVE,
            created_at=datetime.utcnow(),
            created_by_id=uuid.uuid4()
        )
        
        d_id = uuid.uuid4()
        d = CommunicationDelivery(
            id=d_id, 
            campaign_id=c_id, 
            channel="EMAIL", 
            recipient="test_masscomm_e2e@mailinator.com", 
            status="PENDING",
            content="Please ensure you clear stagnant water and use mosquito repellent to prevent Dengue.",
            created_at=datetime.utcnow()
        )
        
        db.add(c)
        db.add(d)
        await db.commit()
        await db.refresh(c)
        await db.refresh(d)
        
        print(f"Created Campaign: {c.name}")
        
    print(f"Generating Email using EmailBuilder...")
    from backend.app.utils.email_builder import build_html_email, build_text_email, generate_subject
    subject = generate_subject(c.name)
    html_content = build_html_email(c.name, d.content, str(d.id))
    plain_text = build_text_email(c.name, d.content, str(d.id))
    
    print(f"Subject: {subject}")
    print(f"HTML Content Length: {len(html_content)}")
    print(f"Plain Text Length: {len(plain_text)}")
    
    print("Attempting to send email via SMTP...")
    service = EmailChannelService()
    try:
        service.send(
            recipient=d.recipient,
            subject=subject,
            content=html_content,
            plain_text=plain_text
        )
        print("SMTP Send Successful!")
    except Exception as e:
        print(f"SMTP Send Failed: {e}")
        
    token = generate_feedback_token(d.id)
    print(f"Feedback Token generated: {token}")
    
    # Wait to simulate network
    await asyncio.sleep(1)
    
    from httpx import ASGITransport
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        # Simulate opening email and clicking positive
        print("Simulating User clicking 'Positive' feedback...")
        res1 = await client.get(f"/api/v1/engagement/feedback/{token}?sentiment=positive")
        print(f"Response code: {res1.status_code}")
        
        # Simulate written feedback submission
        print("Simulating written feedback submission...")
        res2 = await client.post(f"/api/v1/engagement/feedback", json={
            "token": token,
            "sentiment": "Neutral",
            "feedback_text": "This was an informative message."
        })
        print(f"Response code: {res2.status_code}")
        
    async with AsyncSessionLocal() as db:
        from sqlalchemy import select
        fb = (await db.execute(select(Feedback).where(Feedback.delivery_id == d_id))).scalars().first()
        print(f"Final Feedback in DB: Sentiment={fb.sentiment}, Text='{fb.feedback_text}'")

if __name__ == "__main__":
    asyncio.run(run_e2e())
