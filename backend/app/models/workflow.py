from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base

class Workflow(Base):
    """Approval workflows per account"""
    __tablename__ = "workflows"

    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, ForeignKey("accounts.id"), nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    trigger_type = Column(String(50))  # content_post, asset_upload, campaign_launch
    is_active = Column(Boolean, default=True)
    created_by = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    account = relationship("Account", back_populates="workflows")
    steps = relationship("WorkflowStep", back_populates="workflow", cascade="all, delete-orphan", order_by="WorkflowStep.order")
    approval_requests = relationship("ApprovalRequest", back_populates="workflow")

class WorkflowStep(Base):
    """Individual steps in a workflow"""
    __tablename__ = "workflow_steps"

    id = Column(Integer, primary_key=True, index=True)
    workflow_id = Column(Integer, ForeignKey("workflows.id"), nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    order = Column(Integer, nullable=False)
    step_type = Column(String(50), nullable=False)  # approval, notification, condition
    approver_type = Column(String(50))  # user, role, team
    approver_id = Column(Integer)  # ID of user/role/team
    conditions = Column(JSON, default={})
    auto_approve_after_hours = Column(Integer)  # Auto-approve if no response
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    workflow = relationship("Workflow", back_populates="steps")

class ApprovalRequest(Base):
    """Approval request instances"""
    __tablename__ = "approval_requests"

    id = Column(Integer, primary_key=True, index=True)
    workflow_id = Column(Integer, ForeignKey("workflows.id"), nullable=False)
    current_step_id = Column(Integer, ForeignKey("workflow_steps.id"))
    requester_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String(500), nullable=False)
    description = Column(Text)
    content_type = Column(String(50))  # post, asset, campaign
    content_id = Column(Integer)
    content_data = Column(JSON)  # Snapshot of content for approval
    status = Column(String(50), default="pending")  # pending, approved, rejected, cancelled
    priority = Column(String(20), default="normal")
    due_date = Column(DateTime)
    approved_by = Column(Integer, ForeignKey("users.id"))
    approved_at = Column(DateTime)
    rejection_reason = Column(Text)
    comments = Column(JSON, default=[])
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    workflow = relationship("Workflow", back_populates="approval_requests")
    requester = relationship("User", back_populates="approval_requests", foreign_keys=[requester_id])
