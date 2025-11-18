// User types
export interface User {
  id: number;
  email: string;
  full_name: string;
  avatar_url?: string;
  is_active: boolean;
  is_superuser: boolean;
  created_at: string;
  last_login?: string;
  roles: Role[];
}

export interface Role {
  id: number;
  name: string;
  description?: string;
  permissions: Permission[];
}

export interface Permission {
  id: number;
  name: string;
  description?: string;
  category?: string;
}

// Account types
export interface Account {
  id: number;
  name: string;
  slug: string;
  description?: string;
  logo_url?: string;
  website?: string;
  industry?: string;
  timezone: string;
  is_active: boolean;
  owner_id: number;
  settings: Record<string, unknown>;
  created_at: string;
  updated_at: string;
  connected_platforms: ConnectedPlatform[];
  members: AccountMember[];
}

export interface ConnectedPlatform {
  id: number;
  platform: string;
  platform_account_id?: string;
  platform_account_name?: string;
  is_active: boolean;
  last_synced_at?: string;
  created_at: string;
}

export interface AccountMember {
  id: number;
  user_id: number;
  role: string;
  is_active: boolean;
  joined_at?: string;
}

// Team types
export interface Team {
  id: number;
  name: string;
  description?: string;
  created_at: string;
  updated_at: string;
  members: TeamMember[];
}

export interface TeamMember {
  id: number;
  user_id: number;
  role: string;
  joined_at: string;
  is_active: boolean;
}

// Message types
export interface Message {
  id: number;
  account_id: number;
  conversation_id?: number;
  platform: string;
  platform_message_id?: string;
  direction: string;
  sender_name?: string;
  sender_email?: string;
  sender_avatar?: string;
  recipient?: string;
  subject?: string;
  content: string;
  html_content?: string;
  attachments: Record<string, unknown>[];
  metadata: Record<string, unknown>;
  is_read: boolean;
  is_starred: boolean;
  is_archived: boolean;
  sent_at?: string;
  created_at: string;
}

export interface Conversation {
  id: number;
  account_id: number;
  platform: string;
  participant_name?: string;
  participant_avatar?: string;
  subject?: string;
  status: string;
  priority: string;
  assigned_to?: number;
  labels: string[];
  last_message_at?: string;
  created_at: string;
  messages: Message[];
}

// Asset types
export interface Asset {
  id: number;
  account_id: number;
  folder_id?: number;
  name: string;
  description?: string;
  file_type: string;
  mime_type?: string;
  file_size?: number;
  file_url: string;
  thumbnail_url?: string;
  dimensions?: { width: number; height: number };
  duration?: number;
  metadata: Record<string, unknown>;
  uploaded_by?: number;
  is_public: boolean;
  usage_count: number;
  created_at: string;
  updated_at: string;
  tags: AssetTag[];
}

export interface AssetFolder {
  id: number;
  account_id: number;
  parent_id?: number;
  name: string;
  color?: string;
  created_at: string;
}

export interface AssetTag {
  id: number;
  name: string;
  color?: string;
}

// Workflow types
export interface Workflow {
  id: number;
  account_id: number;
  name: string;
  description?: string;
  trigger_type?: string;
  is_active: boolean;
  created_by?: number;
  created_at: string;
  updated_at: string;
  steps: WorkflowStep[];
}

export interface WorkflowStep {
  id: number;
  name: string;
  description?: string;
  order: number;
  step_type: string;
  approver_type?: string;
  approver_id?: number;
  conditions: Record<string, unknown>;
  auto_approve_after_hours?: number;
}

export interface ApprovalRequest {
  id: number;
  workflow_id: number;
  current_step_id?: number;
  requester_id: number;
  title: string;
  description?: string;
  content_type?: string;
  content_id?: number;
  content_data: Record<string, unknown>;
  status: string;
  priority: string;
  due_date?: string;
  approved_by?: number;
  approved_at?: string;
  rejection_reason?: string;
  comments: Record<string, unknown>[];
  created_at: string;
  updated_at: string;
}

// Report types
export interface Report {
  id: number;
  account_id: number;
  template_id?: number;
  name: string;
  description?: string;
  report_type: string;
  date_range_start?: string;
  date_range_end?: string;
  parameters: Record<string, unknown>;
  data?: Record<string, unknown>;
  file_url?: string;
  format: string;
  status: string;
  generated_by?: number;
  generated_at?: string;
  created_at: string;
}

export interface WhiteLabelConfig {
  id: number;
  account_id: number;
  company_name: string;
  logo_url?: string;
  favicon_url?: string;
  primary_color: string;
  secondary_color: string;
  email_from_name?: string;
  email_from_address?: string;
  custom_domain?: string;
  footer_text?: string;
  custom_css?: string;
  report_header_html?: string;
  report_footer_html?: string;
  created_at: string;
  updated_at: string;
}

// Analytics types
export interface DashboardMetrics {
  total_messages: number;
  total_assets: number;
  pending_approvals: number;
  active_accounts: number;
  engagement_rate: number;
  top_performing_accounts: { id: number; name: string; message_count: number }[];
  recent_activity: { id: number; type: string; platform: string; created_at: string }[];
}

// Auth types
export interface AuthToken {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface LoginCredentials {
  username: string;
  password: string;
}

export interface RegisterData {
  email: string;
  password: string;
  full_name: string;
}
