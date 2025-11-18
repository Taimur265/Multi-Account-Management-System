from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from datetime import datetime, timedelta

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.analytics import AnalyticsSnapshot, MetricData
from app.models.account import Account
from app.models.inbox import Message
from app.models.asset import Asset
from app.models.workflow import ApprovalRequest
from app.schemas.analytics import (
    AnalyticsQuery, AnalyticsResponse, CrossAccountAnalytics,
    AnalyticsSnapshotResponse, MetricDataCreate, DashboardMetrics
)

router = APIRouter()

@router.get("/dashboard", response_model=DashboardMetrics)
def get_dashboard_metrics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get dashboard overview metrics"""
    from app.api.endpoints.inbox import get_accessible_account_ids
    accessible_accounts = get_accessible_account_ids(db, current_user)

    # Total messages
    total_messages = db.query(Message).filter(
        Message.account_id.in_(accessible_accounts)
    ).count()

    # Total assets
    total_assets = db.query(Asset).filter(
        Asset.account_id.in_(accessible_accounts)
    ).count()

    # Pending approvals
    pending_approvals = db.query(ApprovalRequest).filter(
        ApprovalRequest.status == "pending"
    ).count()

    # Active accounts
    active_accounts = len(accessible_accounts)

    # Calculate engagement rate (simplified)
    engagement_rate = 0.0
    if total_messages > 0:
        starred = db.query(Message).filter(
            Message.account_id.in_(accessible_accounts),
            Message.is_starred == True
        ).count()
        engagement_rate = (starred / total_messages) * 100

    # Top performing accounts
    top_accounts = db.query(
        Account.id,
        Account.name,
        func.count(Message.id).label('message_count')
    ).join(Message, Account.id == Message.account_id).filter(
        Account.id.in_(accessible_accounts)
    ).group_by(Account.id).order_by(func.count(Message.id).desc()).limit(5).all()

    top_performing = [
        {"id": a.id, "name": a.name, "message_count": a.message_count}
        for a in top_accounts
    ]

    # Recent activity
    recent = db.query(Message).filter(
        Message.account_id.in_(accessible_accounts)
    ).order_by(Message.created_at.desc()).limit(10).all()

    recent_activity = [
        {
            "id": m.id,
            "type": "message",
            "platform": m.platform,
            "created_at": m.created_at.isoformat()
        }
        for m in recent
    ]

    return DashboardMetrics(
        total_messages=total_messages,
        total_assets=total_assets,
        pending_approvals=pending_approvals,
        active_accounts=active_accounts,
        engagement_rate=round(engagement_rate, 2),
        top_performing_accounts=top_performing,
        recent_activity=recent_activity
    )

@router.post("/query", response_model=CrossAccountAnalytics)
def query_analytics(
    query: AnalyticsQuery,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Query cross-account analytics"""
    from app.api.endpoints.inbox import get_accessible_account_ids
    accessible_accounts = get_accessible_account_ids(db, current_user)

    # Filter to accessible accounts
    account_ids = [aid for aid in query.account_ids if aid in accessible_accounts]
    if not account_ids:
        raise HTTPException(status_code=400, detail="No accessible accounts specified")

    accounts_data = []
    totals = {metric: 0 for metric in query.metrics}

    for account_id in account_ids:
        account = db.query(Account).filter(Account.id == account_id).first()
        if not account:
            continue

        # Get snapshots for this account
        snapshots = db.query(AnalyticsSnapshot).filter(
            AnalyticsSnapshot.account_id == account_id,
            AnalyticsSnapshot.date >= query.date_from,
            AnalyticsSnapshot.date <= query.date_to,
            AnalyticsSnapshot.period == query.period
        ).all()

        data = []
        summary = {metric: 0 for metric in query.metrics}

        for snapshot in snapshots:
            point = {"date": snapshot.date.isoformat()}
            for metric in query.metrics:
                value = snapshot.metrics.get(metric, 0)
                point[metric] = value
                summary[metric] += value
                totals[metric] += value
            data.append(point)

        accounts_data.append(AnalyticsResponse(
            account_id=account_id,
            account_name=account.name,
            data=data,
            summary=summary
        ))

    # Calculate comparison
    comparison = {}
    if len(accounts_data) > 1:
        for metric in query.metrics:
            values = [a.summary.get(metric, 0) for a in accounts_data]
            comparison[metric] = {
                "max": max(values),
                "min": min(values),
                "avg": sum(values) / len(values)
            }

    return CrossAccountAnalytics(
        accounts=accounts_data,
        comparison=comparison,
        totals=totals
    )

@router.get("/snapshots", response_model=List[AnalyticsSnapshotResponse])
def list_snapshots(
    account_id: int,
    period: str = "daily",
    date_from: Optional[datetime] = None,
    date_to: Optional[datetime] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List analytics snapshots for an account"""
    query = db.query(AnalyticsSnapshot).filter(
        AnalyticsSnapshot.account_id == account_id,
        AnalyticsSnapshot.period == period
    )

    if date_from:
        query = query.filter(AnalyticsSnapshot.date >= date_from)
    if date_to:
        query = query.filter(AnalyticsSnapshot.date <= date_to)

    snapshots = query.order_by(AnalyticsSnapshot.date.desc()).all()
    return snapshots

@router.post("/metrics")
def record_metric(
    metric_data: MetricDataCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Record a metric data point"""
    metric = MetricData(**metric_data.model_dump())
    db.add(metric)
    db.commit()
    return {"message": "Metric recorded"}

@router.get("/compare")
def compare_accounts(
    account_ids: List[int] = Query(...),
    metrics: List[str] = Query(...),
    date_from: datetime = Query(...),
    date_to: datetime = Query(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Compare metrics across multiple accounts"""
    results = []

    for account_id in account_ids:
        account = db.query(Account).filter(Account.id == account_id).first()
        if not account:
            continue

        account_metrics = {}
        for metric in metrics:
            # Get average for the period
            avg = db.query(func.avg(MetricData.metric_value)).filter(
                MetricData.account_id == account_id,
                MetricData.metric_name == metric,
                MetricData.recorded_at >= date_from,
                MetricData.recorded_at <= date_to
            ).scalar()
            account_metrics[metric] = float(avg) if avg else 0

        results.append({
            "account_id": account_id,
            "account_name": account.name,
            "metrics": account_metrics
        })

    return {"comparison": results}
