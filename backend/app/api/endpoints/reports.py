from fastapi import APIRouter, Depends, HTTPException, status, Query, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.report import Report, ReportTemplate, WhiteLabelConfig
from app.schemas.report import (
    ReportCreate, ReportResponse, ReportTemplateCreate, ReportTemplateResponse,
    WhiteLabelConfigCreate, WhiteLabelConfigUpdate, WhiteLabelConfigResponse
)

router = APIRouter()

@router.get("/", response_model=List[ReportResponse])
def list_reports(
    account_id: Optional[int] = None,
    report_type: Optional[str] = None,
    status: Optional[str] = None,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List generated reports"""
    query = db.query(Report)

    if account_id:
        query = query.filter(Report.account_id == account_id)

    if report_type:
        query = query.filter(Report.report_type == report_type)

    if status:
        query = query.filter(Report.status == status)

    reports = query.order_by(Report.created_at.desc()).offset(skip).limit(limit).all()
    return reports

@router.post("/", response_model=ReportResponse, status_code=status.HTTP_201_CREATED)
def create_report(
    report_data: ReportCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create and generate a new report"""
    report = Report(
        **report_data.model_dump(),
        generated_by=current_user.id,
        status="pending"
    )
    db.add(report)
    db.commit()
    db.refresh(report)

    # Queue report generation
    background_tasks.add_task(generate_report, report.id, db)

    return report

@router.get("/{report_id}", response_model=ReportResponse)
def get_report(
    report_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get report by ID"""
    report = db.query(Report).filter(Report.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    return report

@router.delete("/{report_id}")
def delete_report(
    report_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete report"""
    report = db.query(Report).filter(Report.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    db.delete(report)
    db.commit()
    return {"message": "Report deleted"}

@router.post("/{report_id}/regenerate")
def regenerate_report(
    report_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Regenerate an existing report"""
    report = db.query(Report).filter(Report.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    report.status = "pending"
    db.commit()

    background_tasks.add_task(generate_report, report.id, db)

    return {"message": "Report regeneration queued"}

# Templates
@router.get("/templates/", response_model=List[ReportTemplateResponse])
def list_templates(
    report_type: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List report templates"""
    query = db.query(ReportTemplate)

    if report_type:
        query = query.filter(ReportTemplate.report_type == report_type)

    templates = query.all()
    return templates

@router.post("/templates/", response_model=ReportTemplateResponse)
def create_template(
    template_data: ReportTemplateCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create report template"""
    template = ReportTemplate(
        **template_data.model_dump(),
        created_by=current_user.id
    )
    db.add(template)
    db.commit()
    db.refresh(template)
    return template

# White Label Configuration
@router.get("/white-label/{account_id}", response_model=WhiteLabelConfigResponse)
def get_white_label_config(
    account_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get white label configuration for account"""
    config = db.query(WhiteLabelConfig).filter(
        WhiteLabelConfig.account_id == account_id
    ).first()
    if not config:
        raise HTTPException(status_code=404, detail="White label config not found")
    return config

@router.post("/white-label/", response_model=WhiteLabelConfigResponse)
def create_white_label_config(
    config_data: WhiteLabelConfigCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create white label configuration"""
    # Check if config already exists
    existing = db.query(WhiteLabelConfig).filter(
        WhiteLabelConfig.account_id == config_data.account_id
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Config already exists for this account")

    config = WhiteLabelConfig(**config_data.model_dump())
    db.add(config)
    db.commit()
    db.refresh(config)
    return config

@router.put("/white-label/{account_id}", response_model=WhiteLabelConfigResponse)
def update_white_label_config(
    account_id: int,
    config_data: WhiteLabelConfigUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update white label configuration"""
    config = db.query(WhiteLabelConfig).filter(
        WhiteLabelConfig.account_id == account_id
    ).first()
    if not config:
        raise HTTPException(status_code=404, detail="Config not found")

    for key, value in config_data.model_dump(exclude_unset=True).items():
        setattr(config, key, value)

    db.commit()
    db.refresh(config)
    return config

@router.delete("/white-label/{account_id}")
def delete_white_label_config(
    account_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete white label configuration"""
    config = db.query(WhiteLabelConfig).filter(
        WhiteLabelConfig.account_id == account_id
    ).first()
    if not config:
        raise HTTPException(status_code=404, detail="Config not found")

    db.delete(config)
    db.commit()
    return {"message": "Config deleted"}

def generate_report(report_id: int, db: Session):
    """Background task to generate report"""
    from app.core.database import SessionLocal
    db = SessionLocal()
    try:
        report = db.query(Report).filter(Report.id == report_id).first()
        if not report:
            return

        report.status = "generating"
        db.commit()

        # Generate report data based on type
        report_data = {}
        if report.report_type == "analytics":
            report_data = generate_analytics_report(db, report)
        elif report.report_type == "performance":
            report_data = generate_performance_report(db, report)
        else:
            report_data = {"summary": "Report generated"}

        report.data = report_data
        report.status = "completed"
        report.generated_at = datetime.utcnow()
        db.commit()

    except Exception as e:
        report.status = "failed"
        db.commit()
    finally:
        db.close()

def generate_analytics_report(db: Session, report: Report) -> dict:
    """Generate analytics report data"""
    from app.models.analytics import AnalyticsSnapshot
    from app.models.account import Account

    account = db.query(Account).filter(Account.id == report.account_id).first()

    snapshots = db.query(AnalyticsSnapshot).filter(
        AnalyticsSnapshot.account_id == report.account_id,
        AnalyticsSnapshot.date >= report.date_range_start,
        AnalyticsSnapshot.date <= report.date_range_end
    ).all()

    return {
        "account_name": account.name if account else "Unknown",
        "period": f"{report.date_range_start} to {report.date_range_end}",
        "snapshots_count": len(snapshots),
        "data_points": [s.metrics for s in snapshots]
    }

def generate_performance_report(db: Session, report: Report) -> dict:
    """Generate performance report data"""
    from app.models.inbox import Message
    from app.models.asset import Asset

    message_count = db.query(Message).filter(
        Message.account_id == report.account_id,
        Message.created_at >= report.date_range_start,
        Message.created_at <= report.date_range_end
    ).count()

    asset_count = db.query(Asset).filter(
        Asset.account_id == report.account_id,
        Asset.created_at >= report.date_range_start,
        Asset.created_at <= report.date_range_end
    ).count()

    return {
        "total_messages": message_count,
        "total_assets": asset_count,
        "period": f"{report.date_range_start} to {report.date_range_end}"
    }
