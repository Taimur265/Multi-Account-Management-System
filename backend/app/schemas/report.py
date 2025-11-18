from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime

class ReportBase(BaseModel):
    name: str
    description: Optional[str] = None
    report_type: str

class ReportCreate(ReportBase):
    account_id: int
    template_id: Optional[int] = None
    date_range_start: Optional[datetime] = None
    date_range_end: Optional[datetime] = None
    parameters: Dict[str, Any] = {}
    format: str = "pdf"

class ReportResponse(ReportBase):
    id: int
    account_id: int
    template_id: Optional[int]
    date_range_start: Optional[datetime]
    date_range_end: Optional[datetime]
    parameters: Dict[str, Any]
    data: Optional[Dict[str, Any]]
    file_url: Optional[str]
    format: str
    status: str
    generated_by: Optional[int]
    generated_at: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True

class ReportTemplateCreate(BaseModel):
    name: str
    description: Optional[str] = None
    report_type: str
    config: Dict[str, Any]

class ReportTemplateResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    report_type: str
    config: Dict[str, Any]
    is_system: bool
    created_by: Optional[int]
    created_at: datetime

    class Config:
        from_attributes = True

class WhiteLabelConfigCreate(BaseModel):
    account_id: int
    company_name: str
    logo_url: Optional[str] = None
    favicon_url: Optional[str] = None
    primary_color: str = "#3B82F6"
    secondary_color: str = "#1E40AF"
    email_from_name: Optional[str] = None
    email_from_address: Optional[str] = None
    custom_domain: Optional[str] = None
    footer_text: Optional[str] = None
    custom_css: Optional[str] = None
    report_header_html: Optional[str] = None
    report_footer_html: Optional[str] = None

class WhiteLabelConfigUpdate(BaseModel):
    company_name: Optional[str] = None
    logo_url: Optional[str] = None
    favicon_url: Optional[str] = None
    primary_color: Optional[str] = None
    secondary_color: Optional[str] = None
    email_from_name: Optional[str] = None
    email_from_address: Optional[str] = None
    custom_domain: Optional[str] = None
    footer_text: Optional[str] = None
    custom_css: Optional[str] = None
    report_header_html: Optional[str] = None
    report_footer_html: Optional[str] = None

class WhiteLabelConfigResponse(BaseModel):
    id: int
    account_id: int
    company_name: str
    logo_url: Optional[str]
    favicon_url: Optional[str]
    primary_color: str
    secondary_color: str
    email_from_name: Optional[str]
    email_from_address: Optional[str]
    custom_domain: Optional[str]
    footer_text: Optional[str]
    custom_css: Optional[str]
    report_header_html: Optional[str]
    report_footer_html: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
