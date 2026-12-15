import {
  CharacterConfig,
  CharacterPreset,
  Message,
  Conversation,
  MemoryItem,
  CompanyProfile,
  Customer,
  Invoice,
  SystemTelemetry,
  HardwareInfo,
  ActivityLog
} from '../types';

const API_BASE = 'http://127.0.0.1:8000/api';

async function request<T>(endpoint: string, options: RequestInit = {}): Promise<T> {
  const url = `${API_BASE}${endpoint}`;
  const response = await fetch(url, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options.headers,
    },
  });
  if (!response.ok) {
    const errorText = await response.text();
    throw new Error(`API Error [${response.status}]: ${errorText || response.statusText}`);
  }
  return response.json();
}

export const api = {
  // System & Telemetry
  getHealth: () => request<{ status: string; app: string; version: string }>('/health'),
  getHardware: () => request<HardwareInfo>('/system/hardware'),
  getStatus: () => request<SystemTelemetry>('/system/status'),
  getNetwork: () => request<{ online: boolean }>('/system/network'),

  // AI & Chat
  getAiStatus: () => request<any>('/ai/status'),
  chat: (data: { conversation_id?: string; message: string; model?: string; temperature?: number }) =>
    request<{
      conversation_id: string;
      message_id: string;
      role: string;
      content: string;
      tool_calls: any[];
      executed_tools: any[];
      source: string;
    }>('/ai/chat', { method: 'POST', body: JSON.stringify(data) }),

  // Conversations
  listConversations: () => request<Conversation[]>('/conversations'),
  getConversation: (id: string) => request<{ id: string; title: string; messages: Message[] }>(`/conversations/${id}`),
  deleteConversation: (id: string) => request<{ success: boolean }>(`/conversations/${id}`, { method: 'DELETE' }),
  clearAllConversations: () => request<{ success: boolean }>('/conversations', { method: 'DELETE' }),

  // Character Presets
  getCharacterPresets: () => request<CharacterPreset[]>('/character/presets'),
  saveCharacterPreset: (data: { name: string; config: CharacterConfig; is_active?: boolean }) =>
    request<{ success: boolean; id: number; preset: any }>('/character/presets', { method: 'POST', body: JSON.stringify(data) }),
  activatePreset: (id: number) => request<{ success: boolean; id: number; name: string }>(`/character/presets/${id}/activate`, { method: 'POST' }),
  deletePreset: (id: number) => request<{ success: boolean }>(`/character/presets/${id}`, { method: 'DELETE' }),
  applyCharacterToDesktop: (config: CharacterConfig) =>
    request<{ success: boolean; message: string }>('/character/apply-to-desktop', {
      method: 'POST',
      body: JSON.stringify(config),
    }),

  // Memory
  getMemories: (search?: string, category?: string) => {
    const params = new URLSearchParams();
    if (search) params.append('search', search);
    if (category) params.append('category', category);
    return request<MemoryItem[]>(`/memory?${params.toString()}`);
  },
  addMemory: (data: { key: string; value: string; category?: string; importance?: number }) =>
    request<{ success: boolean; id: number }>('/memory', { method: 'POST', body: JSON.stringify(data) }),
  updateMemory: (id: number, data: { key: string; value: string; category?: string; importance?: number }) =>
    request<{ success: boolean }>(`/memory/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  deleteMemory: (id: number) => request<{ success: boolean }>(`/memory/${id}`, { method: 'DELETE' }),
  exportMemories: () => request<MemoryItem[]>('/memory/export'),
  listBackups: () => request<any[]>('/memory/backups'),
  createBackup: () => request<any>('/memory/backups', { method: 'POST' }),
  restoreBackup: (filename: string) => request<any>('/memory/backups/restore', { method: 'POST', body: JSON.stringify({ filename }) }),

  // Company & Invoices
  getCompanyProfile: () => request<CompanyProfile>('/company/profile'),
  updateCompanyProfile: (data: Partial<CompanyProfile>) =>
    request<{ success: boolean; profile: CompanyProfile }>('/company/profile', { method: 'PUT', body: JSON.stringify(data) }),
  getCustomers: (search?: string) => {
    const url = search ? `/customers?search=${encodeURIComponent(search)}` : '/customers';
    return request<Customer[]>(url);
  },
  createCustomer: (data: Partial<Customer>) => request<Customer>('/customers', { method: 'POST', body: JSON.stringify(data) }),
  updateCustomer: (id: number, data: Partial<Customer>) => request<Customer>(`/customers/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  deleteCustomer: (id: number) => request<{ success: boolean }>(`/customers/${id}`, { method: 'DELETE' }),

  getInvoices: (status?: string) => {
    const url = status ? `/invoices?status=${encodeURIComponent(status)}` : '/invoices';
    return request<Invoice[]>(url);
  },
  createInvoice: (data: any) => request<any>('/invoices', { method: 'POST', body: JSON.stringify(data) }),
  getInvoicePdfUrl: (id: number) => `${API_BASE}/invoices/${id}/pdf`,
  getRevenueSummary: () => request<{
    total_revenue: number;
    pending_revenue: number;
    paid_invoices_count: number;
    unpaid_invoices_count: number;
    total_invoices_count: number;
    chart_data: Array<{ month: string; revenue: number }>;
  }>('/invoices/summary/revenue'),

  // Automation
  launchApp: (appName: string) => request<any>('/automation/launch', { method: 'POST', body: JSON.stringify({ app_name: appName }) }),
  controlVolume: (action: string, level?: number) => request<any>('/automation/volume', { method: 'POST', body: JSON.stringify({ action, level }) }),
  takeScreenshot: () => request<any>('/automation/screenshot', { method: 'POST' }),
  listScreenshots: () => request<any[]>('/automation/screenshots'),
  fileOp: (data: { operation: string; path: string; destination?: string; content?: string; search_query?: string }) =>
    request<any>('/automation/file-op', { method: 'POST', body: JSON.stringify(data) }),
  searchYouTube: (query: string) => request<any>('/automation/youtube', { method: 'POST', body: JSON.stringify({ query }) }),
  webSearch: (query: string) => request<any>('/automation/web-search', { method: 'POST', body: JSON.stringify({ query }) }),
  openUrl: (url: string) => request<any>('/automation/open-url', { method: 'POST', body: JSON.stringify({ url }) }),
  listMusic: () => request<{ success: boolean; tracks: any[]; count: number }>('/automation/music'),
  playMusicTrack: (filePath: string) =>
    request<any>('/automation/file-op', { method: 'POST', body: JSON.stringify({ operation: 'open', path: filePath }) }),
  getActivityLogs: () => request<ActivityLog[]>('/automation/logs'),

  // Documents
  readDocument: (filePath: string) => request<any>('/documents/read', { method: 'POST', body: JSON.stringify({ file_path: filePath }) }),
  organizeFolder: (folderPath: string) => request<any>('/documents/organize', { method: 'POST', body: JSON.stringify({ folder_path: folderPath }) }),

  // Voice
  getVoiceStatus: () => request<any>('/voice/status'),
  synthesizeSpeech: (text: string, voice?: string, speed?: number) =>
    request<any>('/voice/synthesize', { method: 'POST', body: JSON.stringify({ text, voice, speed }) }),

  // Settings
  getSettings: () => request<Record<string, any>>('/settings'),
  updateSettings: (data: Record<string, any>) => request<{ success: boolean }>('/settings', { method: 'POST', body: JSON.stringify(data) }),

  // Connected Apps & Personal Accounts
  getConnectedAppsStatus: () => request<{
    is_online: boolean;
    services: Record<string, {
      name: string;
      connected: boolean;
      configured: boolean;
      account: string | null;
      display_name: string | null;
      scopes: string[];
      category: string;
      icon: string;
      product?: string;
    }>;
  }>('/connected-apps/status'),

  getAppCredentials: (service: string) =>
    request<{ service: string; client_id: string; has_secret: boolean; configured: boolean; redirect_uri: string }>(
      `/connected-apps/credentials?service=${encodeURIComponent(service)}`
    ),

  saveAppCredentials: (data: { service: string; client_id: string; client_secret?: string }) =>
    request<{ success: boolean; message: string }>('/connected-apps/credentials', {
      method: 'POST',
      body: JSON.stringify(data),
    }),

  getAppOAuthUrl: (service: string) =>
    request<{ success: boolean; configured?: boolean; auth_url: string; state: string; service: string; message?: string }>(
      `/connected-apps/oauth/authorize?service=${encodeURIComponent(service)}`
    ),

  disconnectApp: (service: string) =>
    request<{ success: boolean; message: string }>(
      `/connected-apps/disconnect?service=${encodeURIComponent(service)}`,
      { method: 'POST' }
    ),

  testAppConnection: (service: string) =>
    request<{ success: boolean; message: string }>(
      `/connected-apps/test?service=${encodeURIComponent(service)}`,
      { method: 'POST' }
    ),

  executeConnectedTool: (toolName: string, args: Record<string, any> = {}) =>
    request<any>('/connected-apps/tool-exec', {
      method: 'POST',
      body: JSON.stringify({ tool_name: toolName, arguments: args }),
    }),

  summarizeEmails: (query?: string, count: number = 5) =>
    request<{ success: boolean; summary: string; count: number; messages: any[] }>(
      '/connected-apps/summarize-emails',
      {
        method: 'POST',
        body: JSON.stringify({ query: query || '', count }),
      }
    ),
};

