from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.inbox import Message, Conversation
from app.models.account import AccountMember
from app.schemas.inbox import MessageCreate, MessageResponse, ConversationResponse, MessageFilter

router = APIRouter()

@router.get("/messages", response_model=List[MessageResponse])
def list_messages(
    account_ids: Optional[List[int]] = Query(None),
    platforms: Optional[List[str]] = Query(None),
    is_read: Optional[bool] = None,
    is_starred: Optional[bool] = None,
    search: Optional[str] = None,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get unified inbox messages from all accessible accounts"""
    # Get user's accessible account IDs
    accessible_accounts = get_accessible_account_ids(db, current_user)

    query = db.query(Message).filter(Message.account_id.in_(accessible_accounts))

    if account_ids:
        # Filter to requested accounts that user has access to
        filtered_ids = [aid for aid in account_ids if aid in accessible_accounts]
        query = query.filter(Message.account_id.in_(filtered_ids))

    if platforms:
        query = query.filter(Message.platform.in_(platforms))

    if is_read is not None:
        query = query.filter(Message.is_read == is_read)

    if is_starred is not None:
        query = query.filter(Message.is_starred == is_starred)

    if search:
        query = query.filter(
            (Message.subject.ilike(f"%{search}%")) |
            (Message.content.ilike(f"%{search}%")) |
            (Message.sender_name.ilike(f"%{search}%"))
        )

    messages = query.order_by(Message.created_at.desc()).offset(skip).limit(limit).all()
    return messages

@router.get("/conversations", response_model=List[ConversationResponse])
def list_conversations(
    account_ids: Optional[List[int]] = Query(None),
    status: Optional[str] = None,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get conversations from unified inbox"""
    accessible_accounts = get_accessible_account_ids(db, current_user)

    query = db.query(Conversation).filter(Conversation.account_id.in_(accessible_accounts))

    if account_ids:
        filtered_ids = [aid for aid in account_ids if aid in accessible_accounts]
        query = query.filter(Conversation.account_id.in_(filtered_ids))

    if status:
        query = query.filter(Conversation.status == status)

    conversations = query.order_by(Conversation.last_message_at.desc()).offset(skip).limit(limit).all()
    return conversations

@router.post("/messages", response_model=MessageResponse, status_code=status.HTTP_201_CREATED)
def create_message(
    message_data: MessageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create/send a new message"""
    accessible_accounts = get_accessible_account_ids(db, current_user)
    if message_data.account_id not in accessible_accounts:
        raise HTTPException(status_code=403, detail="Not authorized for this account")

    message = Message(
        **message_data.model_dump(),
        sent_at=datetime.utcnow()
    )
    db.add(message)
    db.commit()
    db.refresh(message)
    return message

@router.get("/messages/{message_id}", response_model=MessageResponse)
def get_message(
    message_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get message by ID"""
    message = db.query(Message).filter(Message.id == message_id).first()
    if not message:
        raise HTTPException(status_code=404, detail="Message not found")

    accessible_accounts = get_accessible_account_ids(db, current_user)
    if message.account_id not in accessible_accounts:
        raise HTTPException(status_code=403, detail="Not authorized")

    return message

@router.put("/messages/{message_id}/read")
def mark_as_read(
    message_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Mark message as read"""
    message = db.query(Message).filter(Message.id == message_id).first()
    if not message:
        raise HTTPException(status_code=404, detail="Message not found")

    message.is_read = True
    db.commit()
    return {"message": "Marked as read"}

@router.put("/messages/{message_id}/star")
def toggle_star(
    message_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Toggle star on message"""
    message = db.query(Message).filter(Message.id == message_id).first()
    if not message:
        raise HTTPException(status_code=404, detail="Message not found")

    message.is_starred = not message.is_starred
    db.commit()
    return {"message": "Star toggled", "is_starred": message.is_starred}

@router.put("/messages/{message_id}/archive")
def archive_message(
    message_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Archive message"""
    message = db.query(Message).filter(Message.id == message_id).first()
    if not message:
        raise HTTPException(status_code=404, detail="Message not found")

    message.is_archived = True
    db.commit()
    return {"message": "Message archived"}

@router.get("/stats")
def get_inbox_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get inbox statistics"""
    accessible_accounts = get_accessible_account_ids(db, current_user)

    total = db.query(Message).filter(Message.account_id.in_(accessible_accounts)).count()
    unread = db.query(Message).filter(
        Message.account_id.in_(accessible_accounts),
        Message.is_read == False
    ).count()
    starred = db.query(Message).filter(
        Message.account_id.in_(accessible_accounts),
        Message.is_starred == True
    ).count()

    return {
        "total": total,
        "unread": unread,
        "starred": starred
    }

def get_accessible_account_ids(db: Session, user: User) -> List[int]:
    """Get list of account IDs the user has access to"""
    from app.models.account import Account

    # Owned accounts
    owned = db.query(Account.id).filter(Account.owner_id == user.id).all()

    # Member accounts
    member = db.query(AccountMember.account_id).filter(
        AccountMember.user_id == user.id,
        AccountMember.is_active == True
    ).all()

    return [a[0] for a in owned] + [a[0] for a in member]
