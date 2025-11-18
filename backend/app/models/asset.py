from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, JSON, BigInteger, Table
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base

# Association table for asset tags
asset_tags = Table(
    'asset_tag_associations',
    Base.metadata,
    Column('asset_id', Integer, ForeignKey('assets.id'), primary_key=True),
    Column('tag_id', Integer, ForeignKey('asset_tags.id'), primary_key=True)
)

class Asset(Base):
    """Centralized asset library items"""
    __tablename__ = "assets"

    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, ForeignKey("accounts.id"), nullable=False)
    folder_id = Column(Integer, ForeignKey("asset_folders.id"))
    name = Column(String(255), nullable=False)
    description = Column(Text)
    file_type = Column(String(50), nullable=False)  # image, video, document, audio
    mime_type = Column(String(100))
    file_size = Column(BigInteger)  # in bytes
    file_url = Column(String(1000), nullable=False)
    thumbnail_url = Column(String(1000))
    dimensions = Column(JSON)  # {"width": 1920, "height": 1080}
    duration = Column(Integer)  # for video/audio in seconds
    metadata = Column(JSON, default={})
    uploaded_by = Column(Integer, ForeignKey("users.id"))
    is_public = Column(Boolean, default=False)
    usage_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    account = relationship("Account", back_populates="assets")
    folder = relationship("AssetFolder", back_populates="assets")
    tags = relationship("AssetTag", secondary=asset_tags, back_populates="assets")

class AssetFolder(Base):
    """Folders for organizing assets"""
    __tablename__ = "asset_folders"

    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, ForeignKey("accounts.id"), nullable=False)
    parent_id = Column(Integer, ForeignKey("asset_folders.id"))
    name = Column(String(255), nullable=False)
    color = Column(String(7))  # hex color
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    account = relationship("Account", back_populates="asset_folders")
    assets = relationship("Asset", back_populates="folder")
    subfolders = relationship("AssetFolder", backref="parent", remote_side=[id])

class AssetTag(Base):
    """Tags for categorizing assets"""
    __tablename__ = "asset_tags"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    color = Column(String(7))  # hex color
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    assets = relationship("Asset", secondary=asset_tags, back_populates="tags")
