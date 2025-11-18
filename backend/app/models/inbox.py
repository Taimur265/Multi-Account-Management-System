from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base

class Conversation(Base):
    """Unified conversation threads"""
    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, ForeignKey("accounts.id"), nullable=False)
    platform = Column(String(50), nullable=False)
    platform_conversation_id = Column(String(255))
    participant_name = Column(String(255))
    participant_avatar = Column(String(500))
    participant_platform_id = Column(String(255))
    subject = Column(String(500))
    status = Column(String(50), default="open")  # open, closed, archived
    priority = Column(String(20), default="normal")  # low, normal, high, urgent
    assigned_to = Column(Integer, ForeignKey("users.id"))
    labels = Column(JSON, default=[])
    last_message_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    messages = relationship("Message", back_populates="conversation", cascade="all, delete-orphan")

class Message(Base):
    """Individual messages in unified inbox"""
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, ForeignKey("accounts.id"), nullable=False)
    conversation_id = Column(Integer, ForeignKey("conversations.id"))
    platform = Column(String(50), nullable=False)  # email, facebook, twitter, instagram, etc.
    platform_message_id = Column(String(255))
    direction = Column(String(20), nullable=False)  # inbound, outbound
    sender_name = Column(String(255))
    sender_email = Column(String(255))
    sender_avatar = Column(String(500))
    recipient = Column(String(255))
    subject = Column(String(500))
    content = Column(Text)
    html_content = Column(Text)
    attachments = Column(JSON, default=[])
    metadata = Column(JSON, default={})
    is_read = Column(Boolean, default=False)
    is_starred = Column(Boolean, default=False)
    is_archived = Column(Boolean, default=False)
    sent_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    account = relationship("Account", back_populates="messages")
    conversation = relationship("Conversation", back_populates="messages")
