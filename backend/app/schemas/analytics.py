from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime

class AnalyticsQuery(BaseModel):
    account_ids: List[int]
    platforms: Optional[List[str]] = None
    metrics: List[str]
    date_from: datetime
    date_to: datetime
    period: str = "daily"  # daily, weekly, monthly
    group_by: Optional[str] = None  # account, platform, date

class MetricDataCreate(BaseModel):
    account_id: int
    platform: str
    metric_name: str
    metric_value: float
    metric_type: Optional[str] = None
    dimensions: Dict[str, Any] = {}
    recorded_at: datetime

class MetricDataResponse(BaseModel):
    id: int
    account_id: int
    platform: str
    metric_name: str
    metric_value: float
    metric_type: Optional[str]
    dimensions: Dict[str, Any]
    recorded_at: datetime

    class Config:
        from_attributes = True

class AnalyticsSnapshotResponse(BaseModel):
    id: int
    account_id: int
    platform: Optional[str]
    period: str
    date: datetime
    metrics: Dict[str, Any]
    created_at: datetime

    class Config:
        from_attributes = True

class AnalyticsResponse(BaseModel):
    account_id: int
    account_name: str
    data: List[Dict[str, Any]]
    summary: Dict[str, Any]

class CrossAccountAnalytics(BaseModel):
    accounts: List[AnalyticsResponse]
    comparison: Dict[str, Any]
    totals: Dict[str, Any]

class DashboardMetrics(BaseModel):
    total_messages: int
    total_assets: int
    pending_approvals: int
    active_accounts: int
    engagement_rate: float
    top_performing_accounts: List[Dict[str, Any]]
    recent_activity: List[Dict[str, Any]]
