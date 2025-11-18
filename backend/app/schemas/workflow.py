from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime

class WorkflowStepCreate(BaseModel):
    name: str
    description: Optional[str] = None
    order: int
    step_type: str
    approver_type: Optional[str] = None
    approver_id: Optional[int] = None
    conditions: Dict[str, Any] = {}
    auto_approve_after_hours: Optional[int] = None

class WorkflowStepResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    order: int
    step_type: str
    approver_type: Optional[str]
    approver_id: Optional[int]
    conditions: Dict[str, Any]
    auto_approve_after_hours: Optional[int]

    class Config:
        from_attributes = True

class WorkflowBase(BaseModel):
    name: str
    description: Optional[str] = None
    trigger_type: Optional[str] = None

class WorkflowCreate(WorkflowBase):
    account_id: int
    steps: List[WorkflowStepCreate] = []

class WorkflowUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    trigger_type: Optional[str] = None
    is_active: Optional[bool] = None
    steps: Optional[List[WorkflowStepCreate]] = None

class WorkflowResponse(WorkflowBase):
    id: int
    account_id: int
    is_active: bool
    created_by: Optional[int]
    created_at: datetime
    updated_at: datetime
    steps: List[WorkflowStepResponse] = []

    class Config:
        from_attributes = True

class ApprovalRequestCreate(BaseModel):
    workflow_id: int
    title: str
    description: Optional[str] = None
    content_type: Optional[str] = None
    content_id: Optional[int] = None
    content_data: Dict[str, Any] = {}
    priority: str = "normal"
    due_date: Optional[datetime] = None

class ApprovalComment(BaseModel):
    user_id: int
    comment: str
    created_at: datetime

class ApprovalRequestResponse(BaseModel):
    id: int
    workflow_id: int
    current_step_id: Optional[int]
    requester_id: int
    title: str
    description: Optional[str]
    content_type: Optional[str]
    content_id: Optional[int]
    content_data: Dict[str, Any]
    status: str
    priority: str
    due_date: Optional[datetime]
    approved_by: Optional[int]
    approved_at: Optional[datetime]
    rejection_reason: Optional[str]
    comments: List[Dict[str, Any]]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class ApprovalAction(BaseModel):
    action: str  # approve, reject
    comment: Optional[str] = None
    rejection_reason: Optional[str] = None
