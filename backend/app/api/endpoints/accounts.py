from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.account import Account, ConnectedPlatform, AccountMember
from app.schemas.account import (
    AccountCreate, AccountUpdate, AccountResponse,
    ConnectedPlatformCreate, ConnectedPlatformResponse, AccountMemberCreate
)

router = APIRouter()

@router.get("/", response_model=List[AccountResponse])
def list_accounts(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List accounts accessible to current user"""
    # Get accounts where user is owner or member
    owned = db.query(Account).filter(Account.owner_id == current_user.id)
    member_account_ids = db.query(AccountMember.account_id).filter(
        AccountMember.user_id == current_user.id,
        AccountMember.is_active == True
    ).subquery()
    member = db.query(Account).filter(Account.id.in_(member_account_ids))

    accounts = owned.union(member).offset(skip).limit(limit).all()
    return accounts

@router.post("/", response_model=AccountResponse, status_code=status.HTTP_201_CREATED)
def create_account(
    account_data: AccountCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new account"""
    # Check slug uniqueness
    existing = db.query(Account).filter(Account.slug == account_data.slug).first()
    if existing:
        raise HTTPException(status_code=400, detail="Account slug already exists")

    account = Account(
        **account_data.model_dump(),
        owner_id=current_user.id
    )
    db.add(account)
    db.commit()
    db.refresh(account)
    return account

@router.get("/{account_id}", response_model=AccountResponse)
def get_account(
    account_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get account by ID"""
    account = db.query(Account).filter(Account.id == account_id).first()
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    # Check access
    if account.owner_id != current_user.id:
        member = db.query(AccountMember).filter(
            AccountMember.account_id == account_id,
            AccountMember.user_id == current_user.id,
            AccountMember.is_active == True
        ).first()
        if not member:
            raise HTTPException(status_code=403, detail="Not authorized")

    return account

@router.put("/{account_id}", response_model=AccountResponse)
def update_account(
    account_id: int,
    account_data: AccountUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update account"""
    account = db.query(Account).filter(Account.id == account_id).first()
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    # Check ownership or admin role
    if account.owner_id != current_user.id:
        member = db.query(AccountMember).filter(
            AccountMember.account_id == account_id,
            AccountMember.user_id == current_user.id,
            AccountMember.role == "admin"
        ).first()
        if not member:
            raise HTTPException(status_code=403, detail="Not authorized")

    for key, value in account_data.model_dump(exclude_unset=True).items():
        setattr(account, key, value)

    db.commit()
    db.refresh(account)
    return account

@router.delete("/{account_id}")
def delete_account(
    account_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete account (owner only)"""
    account = db.query(Account).filter(Account.id == account_id).first()
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    if account.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Only owner can delete account")

    db.delete(account)
    db.commit()
    return {"message": "Account deleted successfully"}

# Connected Platforms
@router.post("/{account_id}/platforms", response_model=ConnectedPlatformResponse)
def connect_platform(
    account_id: int,
    platform_data: ConnectedPlatformCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Connect a platform to account via OAuth"""
    account = db.query(Account).filter(Account.id == account_id).first()
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    platform = ConnectedPlatform(
        account_id=account_id,
        **platform_data.model_dump()
    )
    db.add(platform)
    db.commit()
    db.refresh(platform)
    return platform

@router.delete("/{account_id}/platforms/{platform_id}")
def disconnect_platform(
    account_id: int,
    platform_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Disconnect a platform from account"""
    platform = db.query(ConnectedPlatform).filter(
        ConnectedPlatform.id == platform_id,
        ConnectedPlatform.account_id == account_id
    ).first()
    if not platform:
        raise HTTPException(status_code=404, detail="Platform not found")

    db.delete(platform)
    db.commit()
    return {"message": "Platform disconnected"}

# Account Members
@router.post("/{account_id}/members")
def add_member(
    account_id: int,
    member_data: AccountMemberCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Add member to account"""
    account = db.query(Account).filter(Account.id == account_id).first()
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    member = AccountMember(
        account_id=account_id,
        invited_by=current_user.id,
        **member_data.model_dump()
    )
    db.add(member)
    db.commit()
    return {"message": "Member added successfully"}

@router.delete("/{account_id}/members/{user_id}")
def remove_member(
    account_id: int,
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Remove member from account"""
    member = db.query(AccountMember).filter(
        AccountMember.account_id == account_id,
        AccountMember.user_id == user_id
    ).first()
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")

    db.delete(member)
    db.commit()
    return {"message": "Member removed"}
