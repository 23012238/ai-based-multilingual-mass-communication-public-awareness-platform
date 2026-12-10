from uuid import UUID
from datetime import datetime
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, ConfigDict

class AnalyticsSummaryResponse(BaseModel):
    total_campaigns: int
    active_broadcasts: int
    total_reach: int
    avg_deliverability_rate: float
    avg_engagement_rate: float
    supported_languages_count: int

class ChannelPerformanceItem(BaseModel):
    channel_name: str
    messages_dispatched: int
    successful_deliveries: int
    failed_deliveries: int
    delivery_rate: float

class RegionalReachItem(BaseModel):
    region: str
    population_reached: int
    active_campaigns: int

class LanguageReachItem(BaseModel):
    language: str
    code: str
    messages_count: int
    percentage: float
