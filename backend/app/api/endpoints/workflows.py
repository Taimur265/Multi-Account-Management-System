from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.workflow import Workflow, WorkflowStep, ApprovalRequest
from app.schemas.workflow import (
    WorkflowCreate, WorkflowUpdate, WorkflowResponse,
    ApprovalRequestCreate, ApprovalRequestResponse, ApprovalAction
)

router = APIRouter()

@router.get("/", response_model=List[WorkflowResponse])
def list_workflows(
    account_id: Optional[int] = None,
    is_active: Optional[bool] = None,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List approval workflows"""
    query = db.query(Workflow)

    if account_id:
        query = query.filter(Workflow.account_id == account_id)

    if is_active is not None:
        query = query.filter(Workflow.is_active == is_active)

    workflows = query.offset(skip).limit(limit).all()
    return workflows

@router.post("/", response_model=WorkflowResponse, status_code=status.HTTP_201_CREATED)
def create_workflow(
    workflow_data: WorkflowCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new approval workflow"""
    steps_data = workflow_data.steps
    workflow_dict = workflow_data.model_dump(exclude={"steps"})

    workflow = Workflow(**workflow_dict, created_by=current_user.id)
    db.add(workflow)
    db.flush()

    # Create steps
    for step_data in steps_data:
        step = WorkflowStep(workflow_id=workflow.id, **step_data.model_dump())
        db.add(step)

    db.commit()
    db.refresh(workflow)
    return workflow

@router.get("/{workflow_id}", response_model=WorkflowResponse)
def get_workflow(
    workflow_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get workflow by ID"""
    workflow = db.query(Workflow).filter(Workflow.id == workflow_id).first()
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return workflow

@router.put("/{workflow_id}", response_model=WorkflowResponse)
def update_workflow(
    workflow_id: int,
    workflow_data: WorkflowUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update workflow"""
    workflow = db.query(Workflow).filter(Workflow.id == workflow_id).first()
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")

    update_data = workflow_data.model_dump(exclude_unset=True)

    # Handle steps separately
    if "steps" in update_data:
        steps_data = update_data.pop("steps")
        # Delete existing steps
        db.query(WorkflowStep).filter(WorkflowStep.workflow_id == workflow_id).delete()
        # Create new steps
        for step_data in steps_data:
            step = WorkflowStep(workflow_id=workflow_id, **step_data.model_dump())
            db.add(step)

    for key, value in update_data.items():
        setattr(workflow, key, value)

    db.commit()
    db.refresh(workflow)
    return workflow

@router.delete("/{workflow_id}")
def delete_workflow(
    workflow_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete workflow"""
    workflow = db.query(Workflow).filter(Workflow.id == workflow_id).first()
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")

    db.delete(workflow)
    db.commit()
    return {"message": "Workflow deleted"}

# Approval Requests
@router.get("/approvals/", response_model=List[ApprovalRequestResponse])
def list_approval_requests(
    status: Optional[str] = None,
    requester_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List approval requests"""
    query = db.query(ApprovalRequest)

    if status:
        query = query.filter(ApprovalRequest.status == status)

    if requester_id:
        query = query.filter(ApprovalRequest.requester_id == requester_id)

    requests = query.order_by(ApprovalRequest.created_at.desc()).offset(skip).limit(limit).all()
    return requests

@router.post("/approvals/", response_model=ApprovalRequestResponse)
def create_approval_request(
    request_data: ApprovalRequestCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create an approval request"""
    workflow = db.query(Workflow).filter(Workflow.id == request_data.workflow_id).first()
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")

    # Get first step
    first_step = db.query(WorkflowStep).filter(
        WorkflowStep.workflow_id == workflow.id
    ).order_by(WorkflowStep.order).first()

    approval_request = ApprovalRequest(
        **request_data.model_dump(),
        requester_id=current_user.id,
        current_step_id=first_step.id if first_step else None
    )
    db.add(approval_request)
    db.commit()
    db.refresh(approval_request)
    return approval_request

@router.get("/approvals/{request_id}", response_model=ApprovalRequestResponse)
def get_approval_request(
    request_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get approval request by ID"""
    request = db.query(ApprovalRequest).filter(ApprovalRequest.id == request_id).first()
    if not request:
        raise HTTPException(status_code=404, detail="Approval request not found")
    return request

@router.post("/approvals/{request_id}/action")
def process_approval(
    request_id: int,
    action: ApprovalAction,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Approve or reject an approval request"""
    approval_request = db.query(ApprovalRequest).filter(ApprovalRequest.id == request_id).first()
    if not approval_request:
        raise HTTPException(status_code=404, detail="Approval request not found")

    if approval_request.status != "pending":
        raise HTTPException(status_code=400, detail="Request is not pending")

    if action.action == "approve":
        # Check if there are more steps
        current_step = db.query(WorkflowStep).filter(
            WorkflowStep.id == approval_request.current_step_id
        ).first()

        next_step = db.query(WorkflowStep).filter(
            WorkflowStep.workflow_id == approval_request.workflow_id,
            WorkflowStep.order > current_step.order if current_step else WorkflowStep.order > 0
        ).order_by(WorkflowStep.order).first()

        if next_step:
            approval_request.current_step_id = next_step.id
        else:
            approval_request.status = "approved"
            approval_request.approved_by = current_user.id
            approval_request.approved_at = datetime.utcnow()

    elif action.action == "reject":
        approval_request.status = "rejected"
        approval_request.rejection_reason = action.rejection_reason

    # Add comment
    if action.comment:
        if not approval_request.comments:
            approval_request.comments = []
        approval_request.comments.append({
            "user_id": current_user.id,
            "comment": action.comment,
            "created_at": datetime.utcnow().isoformat()
        })

    db.commit()
    return {"message": f"Request {action.action}d successfully"}

@router.get("/approvals/pending/count")
def get_pending_count(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get count of pending approvals"""
    count = db.query(ApprovalRequest).filter(ApprovalRequest.status == "pending").count()
    return {"pending_count": count}
