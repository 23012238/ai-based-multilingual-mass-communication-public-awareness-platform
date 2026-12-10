import asyncio
import os
import sys
import uuid
from datetime import datetime, timedelta
import random

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.app.database.session import AsyncSessionLocal
from backend.app.models.feedback import Feedback
from backend.app.models.campaign import Campaign

async def seed_feedback():
    async with AsyncSessionLocal() as db:
        # Get a campaign id
        from sqlalchemy.future import select
        result = await db.execute(select(Campaign).limit(1))
        campaign = result.scalars().first()
        if not campaign:
            print("No campaigns found, please run the app first to seed campaigns.")
            return

        camp_id = campaign.id
        
        feedbacks = [
            ("Great initiative! Very helpful.", "Positive", "EMAIL"),
            ("I learned a lot from this message. Thanks.", "Positive", "WHATSAPP"),
            ("Please stop sending me these messages.", "Negative", "SMS"),
            ("The information was okay.", "Neutral", "EMAIL"),
            ("Awesome campaign, very well done.", "Positive", "SMS"),
            ("Not relevant to me.", "Negative", "WHATSAPP"),
            ("Okay.", "Neutral", "SMS"),
            ("Excellent resources provided.", "Positive", "EMAIL"),
            ("Could be better.", "Neutral", "SMS"),
            ("Loved the tone of the message.", "Positive", "WHATSAPP"),
        ]
        
        for i in range(30):
            text, sentiment, channel = random.choice(feedbacks)
            
            fb = Feedback(
                id=uuid.uuid4(),
                campaign_id=camp_id,
                feedback_text=text,
                channel=channel,
                sentiment=sentiment,
                sentiment_score=random.uniform(0.7, 0.99) if sentiment == "Positive" else random.uniform(0.1, 0.4) if sentiment == "Negative" else random.uniform(0.4, 0.6),
                language="en",
                created_at=datetime.utcnow() - timedelta(days=random.randint(0, 15))
            )
            db.add(fb)
            
        await db.commit()
        print("Successfully seeded 30 feedback items.")

if __name__ == "__main__":
    asyncio.run(seed_feedback())
