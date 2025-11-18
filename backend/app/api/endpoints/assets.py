from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Optional

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.asset import Asset, AssetFolder, AssetTag
from app.schemas.asset import (
    AssetCreate, AssetUpdate, AssetResponse,
    AssetFolderCreate, AssetFolderResponse, AssetTagResponse
)

router = APIRouter()

@router.get("/", response_model=List[AssetResponse])
def list_assets(
    account_ids: Optional[List[int]] = Query(None),
    folder_id: Optional[int] = None,
    file_types: Optional[List[str]] = Query(None),
    tag_ids: Optional[List[int]] = Query(None),
    search: Optional[str] = None,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List assets from centralized library"""
    from app.api.endpoints.inbox import get_accessible_account_ids
    accessible_accounts = get_accessible_account_ids(db, current_user)

    query = db.query(Asset).filter(Asset.account_id.in_(accessible_accounts))

    if account_ids:
        filtered_ids = [aid for aid in account_ids if aid in accessible_accounts]
        query = query.filter(Asset.account_id.in_(filtered_ids))

    if folder_id:
        query = query.filter(Asset.folder_id == folder_id)

    if file_types:
        query = query.filter(Asset.file_type.in_(file_types))

    if tag_ids:
        query = query.join(Asset.tags).filter(AssetTag.id.in_(tag_ids))

    if search:
        query = query.filter(
            (Asset.name.ilike(f"%{search}%")) |
            (Asset.description.ilike(f"%{search}%"))
        )

    assets = query.order_by(Asset.created_at.desc()).offset(skip).limit(limit).all()
    return assets

@router.post("/", response_model=AssetResponse, status_code=status.HTTP_201_CREATED)
def create_asset(
    asset_data: AssetCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new asset"""
    from app.api.endpoints.inbox import get_accessible_account_ids
    accessible_accounts = get_accessible_account_ids(db, current_user)

    if asset_data.account_id not in accessible_accounts:
        raise HTTPException(status_code=403, detail="Not authorized for this account")

    # Get tags
    tags = []
    if asset_data.tag_ids:
        tags = db.query(AssetTag).filter(AssetTag.id.in_(asset_data.tag_ids)).all()

    asset_dict = asset_data.model_dump(exclude={"tag_ids"})
    asset = Asset(**asset_dict, uploaded_by=current_user.id)
    asset.tags = tags

    db.add(asset)
    db.commit()
    db.refresh(asset)
    return asset

@router.get("/{asset_id}", response_model=AssetResponse)
def get_asset(
    asset_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get asset by ID"""
    asset = db.query(Asset).filter(Asset.id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    return asset

@router.put("/{asset_id}", response_model=AssetResponse)
def update_asset(
    asset_id: int,
    asset_data: AssetUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update asset"""
    asset = db.query(Asset).filter(Asset.id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")

    update_data = asset_data.model_dump(exclude_unset=True)

    if "tag_ids" in update_data:
        tag_ids = update_data.pop("tag_ids")
        asset.tags = db.query(AssetTag).filter(AssetTag.id.in_(tag_ids)).all()

    for key, value in update_data.items():
        setattr(asset, key, value)

    db.commit()
    db.refresh(asset)
    return asset

@router.delete("/{asset_id}")
def delete_asset(
    asset_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete asset"""
    asset = db.query(Asset).filter(Asset.id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")

    db.delete(asset)
    db.commit()
    return {"message": "Asset deleted"}

# Folders
@router.get("/folders/", response_model=List[AssetFolderResponse])
def list_folders(
    account_id: int,
    parent_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List asset folders"""
    query = db.query(AssetFolder).filter(AssetFolder.account_id == account_id)

    if parent_id:
        query = query.filter(AssetFolder.parent_id == parent_id)
    else:
        query = query.filter(AssetFolder.parent_id == None)

    folders = query.all()
    return folders

@router.post("/folders/", response_model=AssetFolderResponse)
def create_folder(
    folder_data: AssetFolderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create asset folder"""
    folder = AssetFolder(**folder_data.model_dump())
    db.add(folder)
    db.commit()
    db.refresh(folder)
    return folder

@router.delete("/folders/{folder_id}")
def delete_folder(
    folder_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete folder"""
    folder = db.query(AssetFolder).filter(AssetFolder.id == folder_id).first()
    if not folder:
        raise HTTPException(status_code=404, detail="Folder not found")

    db.delete(folder)
    db.commit()
    return {"message": "Folder deleted"}

# Tags
@router.get("/tags/", response_model=List[AssetTagResponse])
def list_tags(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List asset tags"""
    tags = db.query(AssetTag).all()
    return tags

@router.post("/tags/", response_model=AssetTagResponse)
def create_tag(
    name: str,
    color: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create asset tag"""
    tag = AssetTag(name=name, color=color)
    db.add(tag)
    db.commit()
    db.refresh(tag)
    return tag
