from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base

class Report(Base):
    """Generated reports"""
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, ForeignKey("accounts.id"), nullable=False)
    template_id = Column(Integer, ForeignKey("report_templates.id"))
    name = Column(String(255), nullable=False)
    description = Column(Text)
    report_type = Column(String(50), nullable=False)  # analytics, performance, audit
    date_range_start = Column(DateTime)
    date_range_end = Column(DateTime)
    parameters = Column(JSON, default={})
    data = Column(JSON)
    file_url = Column(String(1000))  # PDF/Excel export URL
    format = Column(String(20), default="pdf")  # pdf, excel, csv
    status = Column(String(50), default="pending")  # pending, generating, completed, failed
    generated_by = Column(Integer, ForeignKey("users.id"))
    generated_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    account = relationship("Account", back_populates="reports")
    template = relationship("ReportTemplate")

class ReportTemplate(Base):
    """Reusable report templates"""
    __tablename__ = "report_templates"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    report_type = Column(String(50), nullable=False)
    config = Column(JSON, nullable=False)  # Template configuration
    is_system = Column(Boolean, default=False)
    created_by = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class WhiteLabelConfig(Base):
    """White-label configuration per account for agencies"""
    __tablename__ = "white_label_configs"

    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, ForeignKey("accounts.id"), nullable=False, unique=True)
    company_name = Column(String(255), nullable=False)
    logo_url = Column(String(1000))
    favicon_url = Column(String(1000))
    primary_color = Column(String(7), default="#3B82F6")
    secondary_color = Column(String(7), default="#1E40AF")
    email_from_name = Column(String(255))
    email_from_address = Column(String(255))
    custom_domain = Column(String(255))
    footer_text = Column(Text)
    custom_css = Column(Text)
    report_header_html = Column(Text)
    report_footer_html = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    account = relationship("Account", back_populates="white_label_config")
