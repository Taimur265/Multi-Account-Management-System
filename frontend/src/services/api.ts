import axios from 'axios';
import type {
  User, Account, Team, Message, Asset, Workflow,
  ApprovalRequest, Report, DashboardMetrics, AuthToken,
  LoginCredentials, RegisterData, WhiteLabelConfig
} from '../types';

const api = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Handle 401 errors
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('access_token');
      localStorage.removeItem('refresh_token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Auth API
export const authApi = {
  login: async (credentials: LoginCredentials): Promise<AuthToken> => {
    const formData = new URLSearchParams();
    formData.append('username', credentials.username);
    formData.append('password', credentials.password);
    const { data } = await api.post('/auth/login', formData, {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    });
    return data;
  },
  register: async (userData: RegisterData): Promise<User> => {
    const { data } = await api.post('/auth/register', userData);
    return data;
  },
  getMe: async (): Promise<User> => {
    const { data } = await api.get('/auth/me');
    return data;
  },
  refresh: async (refreshToken: string): Promise<AuthToken> => {
    const { data } = await api.post('/auth/refresh', null, {
      params: { refresh_token: refreshToken },
    });
    return data;
  },
};

// Accounts API
export const accountsApi = {
  list: async (): Promise<Account[]> => {
    const { data } = await api.get('/accounts/');
    return data;
  },
  get: async (id: number): Promise<Account> => {
    const { data } = await api.get(`/accounts/${id}`);
    return data;
  },
  create: async (account: Partial<Account>): Promise<Account> => {
    const { data } = await api.post('/accounts/', account);
    return data;
  },
  update: async (id: number, account: Partial<Account>): Promise<Account> => {
    const { data } = await api.put(`/accounts/${id}`, account);
    return data;
  },
  delete: async (id: number): Promise<void> => {
    await api.delete(`/accounts/${id}`);
  },
  addMember: async (accountId: number, userId: number, role: string): Promise<void> => {
    await api.post(`/accounts/${accountId}/members`, { user_id: userId, role });
  },
  removeMember: async (accountId: number, userId: number): Promise<void> => {
    await api.delete(`/accounts/${accountId}/members/${userId}`);
  },
};

// Teams API
export const teamsApi = {
  list: async (): Promise<Team[]> => {
    const { data } = await api.get('/teams/');
    return data;
  },
  get: async (id: number): Promise<Team> => {
    const { data } = await api.get(`/teams/${id}`);
    return data;
  },
  create: async (team: Partial<Team>): Promise<Team> => {
    const { data } = await api.post('/teams/', team);
    return data;
  },
  update: async (id: number, team: Partial<Team>): Promise<Team> => {
    const { data } = await api.put(`/teams/${id}`, team);
    return data;
  },
  delete: async (id: number): Promise<void> => {
    await api.delete(`/teams/${id}`);
  },
};

// Inbox API
export const inboxApi = {
  listMessages: async (params?: {
    account_ids?: number[];
    platforms?: string[];
    is_read?: boolean;
    search?: string;
  }): Promise<Message[]> => {
    const { data } = await api.get('/inbox/messages', { params });
    return data;
  },
  getMessage: async (id: number): Promise<Message> => {
    const { data } = await api.get(`/inbox/messages/${id}`);
    return data;
  },
  markAsRead: async (id: number): Promise<void> => {
    await api.put(`/inbox/messages/${id}/read`);
  },
  toggleStar: async (id: number): Promise<{ is_starred: boolean }> => {
    const { data } = await api.put(`/inbox/messages/${id}/star`);
    return data;
  },
  archiveMessage: async (id: number): Promise<void> => {
    await api.put(`/inbox/messages/${id}/archive`);
  },
  getStats: async (): Promise<{ total: number; unread: number; starred: number }> => {
    const { data } = await api.get('/inbox/stats');
    return data;
  },
};

// Assets API
export const assetsApi = {
  list: async (params?: {
    account_ids?: number[];
    folder_id?: number;
    file_types?: string[];
    search?: string;
  }): Promise<Asset[]> => {
    const { data } = await api.get('/assets/', { params });
    return data;
  },
  get: async (id: number): Promise<Asset> => {
    const { data } = await api.get(`/assets/${id}`);
    return data;
  },
  create: async (asset: Partial<Asset>): Promise<Asset> => {
    const { data } = await api.post('/assets/', asset);
    return data;
  },
  update: async (id: number, asset: Partial<Asset>): Promise<Asset> => {
    const { data } = await api.put(`/assets/${id}`, asset);
    return data;
  },
  delete: async (id: number): Promise<void> => {
    await api.delete(`/assets/${id}`);
  },
  listFolders: async (accountId: number): Promise<{ id: number; name: string }[]> => {
    const { data } = await api.get('/assets/folders/', { params: { account_id: accountId } });
    return data;
  },
  listTags: async (): Promise<{ id: number; name: string; color?: string }[]> => {
    const { data } = await api.get('/assets/tags/');
    return data;
  },
};

// Workflows API
export const workflowsApi = {
  list: async (accountId?: number): Promise<Workflow[]> => {
    const { data } = await api.get('/workflows/', { params: { account_id: accountId } });
    return data;
  },
  get: async (id: number): Promise<Workflow> => {
    const { data } = await api.get(`/workflows/${id}`);
    return data;
  },
  create: async (workflow: Partial<Workflow>): Promise<Workflow> => {
    const { data } = await api.post('/workflows/', workflow);
    return data;
  },
  update: async (id: number, workflow: Partial<Workflow>): Promise<Workflow> => {
    const { data } = await api.put(`/workflows/${id}`, workflow);
    return data;
  },
  delete: async (id: number): Promise<void> => {
    await api.delete(`/workflows/${id}`);
  },
  listApprovals: async (status?: string): Promise<ApprovalRequest[]> => {
    const { data } = await api.get('/workflows/approvals/', { params: { status } });
    return data;
  },
  createApproval: async (approval: Partial<ApprovalRequest>): Promise<ApprovalRequest> => {
    const { data } = await api.post('/workflows/approvals/', approval);
    return data;
  },
  processApproval: async (id: number, action: string, comment?: string): Promise<void> => {
    await api.post(`/workflows/approvals/${id}/action`, { action, comment });
  },
  getPendingCount: async (): Promise<{ pending_count: number }> => {
    const { data } = await api.get('/workflows/approvals/pending/count');
    return data;
  },
};

// Analytics API
export const analyticsApi = {
  getDashboard: async (): Promise<DashboardMetrics> => {
    const { data } = await api.get('/analytics/dashboard');
    return data;
  },
  query: async (params: {
    account_ids: number[];
    metrics: string[];
    date_from: string;
    date_to: string;
    period?: string;
  }): Promise<unknown> => {
    const { data } = await api.post('/analytics/query', params);
    return data;
  },
  compare: async (params: {
    account_ids: number[];
    metrics: string[];
    date_from: string;
    date_to: string;
  }): Promise<unknown> => {
    const { data } = await api.get('/analytics/compare', { params });
    return data;
  },
};

// Reports API
export const reportsApi = {
  list: async (accountId?: number): Promise<Report[]> => {
    const { data } = await api.get('/reports/', { params: { account_id: accountId } });
    return data;
  },
  get: async (id: number): Promise<Report> => {
    const { data } = await api.get(`/reports/${id}`);
    return data;
  },
  create: async (report: Partial<Report>): Promise<Report> => {
    const { data } = await api.post('/reports/', report);
    return data;
  },
  delete: async (id: number): Promise<void> => {
    await api.delete(`/reports/${id}`);
  },
  regenerate: async (id: number): Promise<void> => {
    await api.post(`/reports/${id}/regenerate`);
  },
  getWhiteLabel: async (accountId: number): Promise<WhiteLabelConfig> => {
    const { data } = await api.get(`/reports/white-label/${accountId}`);
    return data;
  },
  updateWhiteLabel: async (accountId: number, config: Partial<WhiteLabelConfig>): Promise<WhiteLabelConfig> => {
    const { data } = await api.put(`/reports/white-label/${accountId}`, config);
    return data;
  },
};

export default api;
