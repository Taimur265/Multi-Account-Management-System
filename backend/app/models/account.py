from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base

class Account(Base):
    """Multi-tenant account representing a brand/client"""
    __tablename__ = "accounts"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    slug = Column(String(100), unique=True, index=True, nullable=False)
    description = Column(Text)
    logo_url = Column(String(500))
    website = Column(String(500))
    industry = Column(String(100))
    timezone = Column(String(50), default="UTC")
    is_active = Column(Boolean, default=True)
    settings = Column(JSON, default={})
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Owner
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    owner = relationship("User", back_populates="owned_accounts")

    # Relationships
    connected_platforms = relationship("ConnectedPlatform", back_populates="account", cascade="all, delete-orphan")
    members = relationship("AccountMember", back_populates="account", cascade="all, delete-orphan")
    messages = relationship("Message", back_populates="account", cascade="all, delete-orphan")
    assets = relationship("Asset", back_populates="account", cascade="all, delete-orphan")
    asset_folders = relationship("AssetFolder", back_populates="account", cascade="all, delete-orphan")
    workflows = relationship("Workflow", back_populates="account", cascade="all, delete-orphan")
    analytics_snapshots = relationship("AnalyticsSnapshot", back_populates="account", cascade="all, delete-orphan")
    reports = relationship("Report", back_populates="account", cascade="all, delete-orphan")
    white_label_config = relationship("WhiteLabelConfig", back_populates="account", uselist=False, cascade="all, delete-orphan")

class ConnectedPlatform(Base):
    """OAuth connected social/marketing platforms"""
    __tablename__ = "connected_platforms"

    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, ForeignKey("accounts.id"), nullable=False)
    platform = Column(String(50), nullable=False)  # google, facebook, twitter, linkedin, etc.
    platform_account_id = Column(String(255))
    platform_account_name = Column(String(255))
    access_token = Column(Text)  # Encrypted
    refresh_token = Column(Text)  # Encrypted
    token_expires_at = Column(DateTime)
    scopes = Column(JSON, default=[])
    is_active = Column(Boolean, default=True)
    last_synced_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    account = relationship("Account", back_populates="connected_platforms")

class AccountMember(Base):
    """Users with access to specific accounts"""
    __tablename__ = "account_members"

    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, ForeignKey("accounts.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    role = Column(String(50), default="member")  # owner, admin, member, viewer
    permissions = Column(JSON, default=[])  # Account-specific permissions
    invited_by = Column(Integer, ForeignKey("users.id"))
    invited_at = Column(DateTime, default=datetime.utcnow)
    joined_at = Column(DateTime)
    is_active = Column(Boolean, default=True)

    # Relationships
    account = relationship("Account", back_populates="members")
    user = relationship("User", back_populates="account_memberships", foreign_keys=[user_id])
