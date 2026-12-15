import React, { useState, useEffect } from 'react';
import {
  Mail,
  Music,
  Calendar,
  FolderOpen,
  ShieldCheck,
  CheckCircle2,
  XCircle,
  AlertTriangle,
  RefreshCw,
  ExternalLink,
  Play,
  Pause,
  SkipForward,
  SkipBack,
  Volume2,
  Search,
  Send,
  Plus,
  Trash2,
  Key,
  Wifi,
  WifiOff,
  Sparkles,
  Info,
  Lock,
  Copy,
  Check,
} from 'lucide-react';
import { api } from '../services/api';
import { mcAudio } from '../utils/minecraftAudio';
import { McButton } from '../components/minecraft/McButton';
import { McBadge } from '../components/minecraft/McBadge';

export const ConnectedApps: React.FC = () => {
  const [loading, setLoading] = useState<boolean>(true);
  const [isOnline, setIsOnline] = useState<boolean>(true);
  const [services, setServices] = useState<Record<string, any>>({});
  const [activeTab, setActiveTab] = useState<'gmail' | 'spotify' | 'calendar' | 'drive'>('gmail');
  const [statusMessage, setStatusMessage] = useState<{ text: string; type: 'success' | 'error' | 'info' } | null>(null);

  // Credentials Modal
  const [showCredsModal, setShowCredsModal] = useState<boolean>(false);
  const [credsService, setCredsService] = useState<'google' | 'spotify'>('google');
  const [clientIdInput, setClientIdInput] = useState<string>('');
  const [clientSecretInput, setClientSecretInput] = useState<string>('');
  const [copiedRedirectUri, setCopiedRedirectUri] = useState<boolean>(false);
  const REDIRECT_URI = 'http://localhost:8000/api/connected-apps/oauth/callback';

  const openCredsModal = async (service: 'google' | 'spotify' = 'google') => {
    setCredsService(service);
    try {
      const creds = await api.getAppCredentials(service);
      if (creds.client_id && !creds.client_id.includes('YOUR_')) {
        setClientIdInput(creds.client_id);
      } else {
        setClientIdInput('');
      }
    } catch {
      setClientIdInput('');
    }
    setClientSecretInput('');
    setShowCredsModal(true);
  };

  const copyRedirectUri = () => {
    navigator.clipboard.writeText(REDIRECT_URI);
    setCopiedRedirectUri(true);
    setTimeout(() => setCopiedRedirectUri(false), 2500);
  };

  // Confirmation Modal
  const [confirmModal, setConfirmModal] = useState<{
    isOpen: boolean;
    title: string;
    description: string;
    onConfirm: () => void;
  }>({
    isOpen: false,
    title: '',
    description: '',
    onConfirm: () => {},
  });

  // Gmail Workspace State
  const [gmailMessages, setGmailMessages] = useState<any[]>([]);
  const [gmailLoading, setGmailLoading] = useState<boolean>(false);
  const [gmailSearchQuery, setGmailSearchQuery] = useState<string>('');
  const [emailSummary, setEmailSummary] = useState<string>('');
  const [draftTo, setDraftTo] = useState<string>('');
  const [draftSubject, setDraftSubject] = useState<string>('');
  const [draftBody, setDraftBody] = useState<string>('');

  // Spotify Workspace State
  const [nowPlaying, setNowPlaying] = useState<any>(null);
  const [spotifySearchQuery, setSpotifySearchQuery] = useState<string>('');
  const [searchResults, setSearchResults] = useState<any[]>([]);
  const [spotifyDevices, setSpotifyDevices] = useState<any[]>([]);

  // Calendar Workspace State
  const [calendarEvents, setCalendarEvents] = useState<any[]>([]);
  const [newMeetingSummary, setNewMeetingSummary] = useState<string>('');
  const [newMeetingTime, setNewMeetingTime] = useState<string>('');

  // Drive Workspace State
  const [driveFiles, setDriveFiles] = useState<any[]>([]);
  const [driveSearchQuery, setDriveSearchQuery] = useState<string>('');
  const [viewingFileContent, setViewingFileContent] = useState<{ name: string; content: string } | null>(null);

  // Load status
  const fetchStatus = async () => {
    try {
      setLoading(true);
      const res = await api.getConnectedAppsStatus();
      setIsOnline(res.is_online);
      setServices(res.services || {});
    } catch (e: any) {
      console.error('Failed to load connected apps status', e);
      setStatusMessage({ text: 'Failed to contact backend service: ' + e.message, type: 'error' });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchStatus();
    const interval = setInterval(fetchStatus, 30000);
    return () => clearInterval(interval);
  }, []);

  // Connect via OAuth
  const handleConnect = async (serviceName: string) => {
    const isGoogle = ['gmail', 'calendar', 'drive', 'google'].includes(serviceName);
    const targetService: 'google' | 'spotify' = isGoogle ? 'google' : 'spotify';
    const currentSvc = services[serviceName] || services[targetService] || {};

    // Guard: If not configured, immediately open Credentials setup modal
    if (!currentSvc.configured) {
      await openCredsModal(targetService);
      setStatusMessage({
        text: `Google OAuth Client ID required. Please enter your Google Cloud credentials to connect ${currentSvc.name || serviceName}.`,
        type: 'info',
      });
      return;
    }

    try {
      setStatusMessage({ text: `Generating secure OAuth link for ${serviceName}...`, type: 'info' });
      const res = await api.getAppOAuthUrl(serviceName);
      if (res.configured === false) {
        await openCredsModal(targetService);
        setStatusMessage({
          text: `Google OAuth Client ID required. Follow the steps below to configure your credentials.`,
          type: 'info',
        });
        return;
      }

      if (res.success && res.auth_url) {
        window.open(res.auth_url, '_blank');
        setStatusMessage({
          text: `Opened official Google sign-in. Complete authentication in your browser to link ${serviceName}.`,
          type: 'info',
        });
      }
    } catch (e: any) {
      if (e.message?.includes('not configured')) {
        await openCredsModal(targetService);
      }
      setStatusMessage({ text: `OAuth Setup: ${e.message}`, type: 'error' });
    }
  };

  const handleDisconnect = async (serviceName: string) => {
    setConfirmModal({
      isOpen: true,
      title: `Disconnect ${serviceName.toUpperCase()}?`,
      description: `This will revoke tokens and remove credentials from your Windows DPAPI vault. GOKU will no longer be able to access your ${serviceName} account.`,
      onConfirm: async () => {
        try {
          const res = await api.disconnectApp(serviceName);
          setStatusMessage({ text: res.message, type: 'success' });
          fetchStatus();
        } catch (e: any) {
          setStatusMessage({ text: `Disconnect failed: ${e.message}`, type: 'error' });
        }
      },
    });
  };

  const handleTestConnection = async (serviceName: string) => {
    try {
      setStatusMessage({ text: `Pinging ${serviceName} API...`, type: 'info' });
      const res = await api.testAppConnection(serviceName);
      if (res.success) {
        setStatusMessage({ text: res.message, type: 'success' });
      } else {
        setStatusMessage({ text: `Connection test warning: ${res.message}`, type: 'error' });
      }
    } catch (e: any) {
      setStatusMessage({ text: `Test error: ${e.message}`, type: 'error' });
    }
  };

  // Gmail Handlers
  const loadGmailInbox = async () => {
    try {
      setGmailLoading(true);
      const res = await api.executeConnectedTool('gmail.search_emails', {
        query: gmailSearchQuery,
        max_results: 8,
      });
      if (res.success) {
        setGmailMessages(res.messages || []);
      } else {
        setStatusMessage({ text: res.error || 'Failed to fetch emails', type: 'error' });
      }
    } catch (e: any) {
      setStatusMessage({ text: e.message, type: 'error' });
    } finally {
      setGmailLoading(false);
    }
  };

  const handleSummarizeEmails = async () => {
    try {
      setStatusMessage({ text: 'Analyzing inbox with local AI summarizer...', type: 'info' });
      const res = await api.summarizeEmails(gmailSearchQuery, 5);
      if (res.success) {
        setEmailSummary(res.summary);
        setStatusMessage({ text: 'Email summary generated!', type: 'success' });
      }
    } catch (e: any) {
      setStatusMessage({ text: e.message, type: 'error' });
    }
  };

  const handleCreateDraft = async () => {
    if (!draftTo || !draftBody) {
      setStatusMessage({ text: 'Recipient and Body are required for a draft.', type: 'error' });
      return;
    }
    try {
      const res = await api.executeConnectedTool('gmail.create_draft', {
        to: draftTo,
        subject: draftSubject || 'Message from GOKU AI',
        body: draftBody,
      });
      if (res.success) {
        setStatusMessage({ text: 'Draft created in your Gmail account!', type: 'success' });
        setDraftSubject('');
        setDraftBody('');
      } else {
        setStatusMessage({ text: res.error, type: 'error' });
      }
    } catch (e: any) {
      setStatusMessage({ text: e.message, type: 'error' });
    }
  };

  const handleSendEmailPrompt = () => {
    if (!draftTo || !draftBody) {
      setStatusMessage({ text: 'Please fill in recipient and email content.', type: 'error' });
      return;
    }
    setConfirmModal({
      isOpen: true,
      title: 'Send Email Confirmation',
      description: `Are you sure you want GOKU to send an official email to "${draftTo}" with subject "${draftSubject || 'Message from GOKU AI'}"?`,
      onConfirm: async () => {
        try {
          const res = await api.executeConnectedTool('gmail.send_email', {
            to: draftTo,
            subject: draftSubject || 'Message from GOKU AI',
            body: draftBody,
            confirmed: true,
          });
          if (res.success) {
            setStatusMessage({ text: res.message || 'Email sent successfully!', type: 'success' });
            setDraftTo('');
            setDraftSubject('');
            setDraftBody('');
          } else {
            setStatusMessage({ text: res.error, type: 'error' });
          }
        } catch (e: any) {
          setStatusMessage({ text: e.message, type: 'error' });
        }
      },
    });
  };

  // Spotify Handlers
  const fetchNowPlaying = async () => {
    try {
      const res = await api.executeConnectedTool('spotify.get_currently_playing', {});
      if (res.success) {
        setNowPlaying(res);
      }
    } catch (e) {
      // silent
    }
  };

  const handleSpotifyPlayback = async (action: 'play' | 'pause' | 'skip_next' | 'skip_prev') => {
    try {
      let res;
      if (action === 'pause') res = await api.executeConnectedTool('spotify.pause_playback', {});
      else if (action === 'play') res = await api.executeConnectedTool('spotify.resume_playback', {});
      else if (action === 'skip_next') res = await api.executeConnectedTool('spotify.skip_track', { direction: 'next' });
      else if (action === 'skip_prev') res = await api.executeConnectedTool('spotify.skip_track', { direction: 'prev' });
      if (res?.success) {
        setStatusMessage({ text: res.message, type: 'success' });
        setTimeout(fetchNowPlaying, 800);
      } else {
        setStatusMessage({ text: res?.error || 'Spotify playback error', type: 'error' });
      }
    } catch (e: any) {
      setStatusMessage({ text: e.message, type: 'error' });
    }
  };

  const handleSearchSpotify = async () => {
    if (!spotifySearchQuery) return;
    try {
      const res = await api.executeConnectedTool('spotify.search_tracks', { query: spotifySearchQuery, limit: 6 });
      if (res.success) {
        setSearchResults(res.tracks || []);
      }
    } catch (e: any) {
      setStatusMessage({ text: e.message, type: 'error' });
    }
  };

  const handlePlaySelectedTrack = async (uri: string, name: string) => {
    try {
      const res = await api.executeConnectedTool('spotify.play_track', { query: uri });
      if (res.success) {
        setStatusMessage({ text: `Playing '${name}' on Spotify!`, type: 'success' });
        setTimeout(fetchNowPlaying, 1000);
      } else {
        setStatusMessage({ text: res.error, type: 'error' });
      }
    } catch (e: any) {
      setStatusMessage({ text: e.message, type: 'error' });
    }
  };

  // Calendar Handlers
  const loadCalendarEvents = async () => {
    try {
      const res = await api.executeConnectedTool('calendar.get_daily_schedule', {});
      if (res.success) {
        setCalendarEvents(res.events || []);
      }
    } catch (e: any) {
      setStatusMessage({ text: e.message, type: 'error' });
    }
  };

  const handleCreateMeeting = async () => {
    if (!newMeetingSummary) return;
    try {
      const res = await api.executeConnectedTool('calendar.create_event', {
        summary: newMeetingSummary,
        start_time: newMeetingTime || new Date(Date.now() + 3600000).toISOString(),
        description: 'Scheduled via GOKU Connected Apps',
      });
      if (res.success) {
        setStatusMessage({ text: res.message, type: 'success' });
        setNewMeetingSummary('');
        loadCalendarEvents();
      } else {
        setStatusMessage({ text: res.error, type: 'error' });
      }
    } catch (e: any) {
      setStatusMessage({ text: e.message, type: 'error' });
    }
  };

  // Drive Handlers
  const handleDriveSearch = async () => {
    try {
      const res = await api.executeConnectedTool('drive.find_documents', { query: driveSearchQuery });
      if (res.success) {
        setDriveFiles(res.files || []);
      }
    } catch (e: any) {
      setStatusMessage({ text: e.message, type: 'error' });
    }
  };

  const handleReadDriveFile = async (fileId: string, fileName: string) => {
    try {
      const res = await api.executeConnectedTool('drive.read_file_content', { file_id: fileId });
      if (res.success) {
        setViewingFileContent({ name: fileName, content: res.content });
      } else {
        setStatusMessage({ text: res.error, type: 'error' });
      }
    } catch (e: any) {
      setStatusMessage({ text: e.message, type: 'error' });
    }
  };

  // Save Credentials Modal
  const handleSaveCredentials = async () => {
    if (!clientIdInput.trim()) {
      setStatusMessage({ text: 'Client ID is required.', type: 'error' });
      return;
    }
    try {
      const res = await api.saveAppCredentials({
        service: credsService,
        client_id: clientIdInput.trim(),
        client_secret: clientSecretInput.trim(),
      });
      if (res.success) {
        setStatusMessage({ text: `${res.message} Launching Google authentication now...`, type: 'success' });
        setShowCredsModal(false);
        await fetchStatus();

        // Immediately launch OAuth in browser so user connects cleanly
        try {
          const authRes = await api.getAppOAuthUrl(credsService);
          if (authRes.success && authRes.auth_url) {
            window.open(authRes.auth_url, '_blank');
          }
        } catch (authErr: any) {
          setStatusMessage({ text: `Credentials saved! Click 'Connect ${credsService}' to complete sign in.`, type: 'info' });
        }
      }
    } catch (e: any) {
      setStatusMessage({ text: e.message, type: 'error' });
    }
  };

  const currentApp = services[activeTab] || {};

  return (
    <div className="h-full flex flex-col bg-[#181a1d] text-slate-100 overflow-y-auto p-5 space-y-5 font-mono select-none">
      {/* Top Banner / Security Status */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-3 p-3 bg-[#23252a] border-4 border-[#181a1d] shadow-md">
        <div className="flex items-center space-x-3">
          <div className="w-10 h-10 bg-[#a32222] border-2 border-t-[#e65c5c] border-l-[#e65c5c] border-b-[#5c1313] border-r-[#5c1313] flex items-center justify-center text-xl shadow">
            🔗
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-sm font-black text-white uppercase tracking-wider">Connected Accounts & Redstone Hub</h1>
              <McBadge variant="green">DPAPI VAULT</McBadge>
            </div>
            <p className="text-[10px] text-slate-400 mt-0.5">
              Secure OAuth 2.0 PKCE authentication for Gmail, Spotify, Google Calendar, and Google Drive
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <div className={`px-2.5 py-1 text-[10px] font-bold flex items-center gap-1.5 border-2 ${
            isOnline ? 'bg-[#181a1d] border-[#439b28] text-[#55AA33]' : 'bg-[#181a1d] border-[#a32222] text-[#e65c5c]'
          }`}>
            {isOnline ? <Wifi className="w-3 h-3" /> : <WifiOff className="w-3 h-3" />}
            {isOnline ? 'ONLINE SYNC' : 'OFFLINE MODE'}
          </div>

          <McButton
            variant="wood"
            size="sm"
            onClick={() => openCredsModal(activeTab === 'spotify' ? 'spotify' : 'google')}
            icon={<Key className="w-3.5 h-3.5" />}
          >
            CREDENTIALS
          </McButton>

          <McButton
            variant="stone"
            size="sm"
            onClick={fetchStatus}
            disabled={loading}
            title="Refresh Status"
            icon={<RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} />}
          >
            REFRESH
          </McButton>
        </div>
      </div>

      {/* Global Status Message */}
      {statusMessage && (
        <div className={`p-2.5 text-xs font-bold flex items-center justify-between border-2 ${
          statusMessage.type === 'success'
            ? 'bg-[#181a1d] border-[#439b28] text-[#55AA33]'
            : statusMessage.type === 'error'
            ? 'bg-[#181a1d] border-[#a32222] text-[#e65c5c]'
            : 'bg-[#181a1d] border-[#0099cc] text-[#00CFFF]'
        }`}>
          <span>{statusMessage.text}</span>
          <button onClick={() => setStatusMessage(null)} className="text-slate-400 hover:text-white text-xs font-bold ml-4">
            ✕
          </button>
        </div>
      )}

      {/* 4 App Cards Grid: Square Inventory Slots */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-3">
        {[
          { id: 'gmail', name: 'Gmail', icon: Mail, tag: 'MAIL', emoji: '✉️' },
          { id: 'spotify', name: 'Spotify', icon: Music, tag: 'MUSIC', emoji: '🎵' },
          { id: 'calendar', name: 'Calendar', icon: Calendar, tag: 'PLAN', emoji: '📅' },
          { id: 'drive', name: 'Google Drive', icon: FolderOpen, tag: 'DRIVE', emoji: '📁' },
        ].map((item) => {
          const svc = services[item.id] || {};
          const isConnected = svc.connected;
          const isSelected = activeTab === item.id;

          return (
            <div
              key={item.id}
              onClick={() => {
                mcAudio.playPop();
                setActiveTab(item.id as any);
              }}
              className={`p-3 cursor-pointer select-none transition border-2 ${
                isSelected
                  ? 'bg-[#3b8526]/40 border-[#77dd44] shadow-[0_0_8px_#439b28]'
                  : 'bg-[#292929] hover:bg-[#33353b] border-t-[#767e88] border-l-[#767e88] border-b-[#1e2024] border-r-[#1e2024]'
              }`}
            >
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-2.5">
                  <span className="text-2xl drop-shadow-[0_2px_2px_#000]">{item.emoji}</span>
                  <div>
                    <h3 className="text-xs font-black text-white uppercase">{item.name}</h3>
                    <p className="text-[10px] text-slate-400 truncate max-w-[130px]">
                      {isConnected ? svc.account || 'Account Linked' : 'Not Connected'}
                    </p>
                  </div>
                </div>

                <McBadge variant={isConnected ? 'green' : 'stone'}>
                  {isConnected ? 'LINKED' : 'OFF'}
                </McBadge>
              </div>
            </div>
          );
        })}
      </div>

      {/* Main Workspace for Selected App */}
      <div className="flex-1 bg-[#292929] border-4 border-t-[#767e88] border-l-[#767e88] border-b-[#1e2024] border-r-[#1e2024] p-5 shadow-xl flex flex-col space-y-5">
        {/* App Workspace Header */}
        <div className="flex flex-col md:flex-row md:items-center justify-between pb-5 border-b border-charcoal-700 gap-4">
          <div className="flex items-center space-x-3">
            {activeTab === 'gmail' && <Mail className="w-6 h-6 text-rose-400" />}
            {activeTab === 'spotify' && <Music className="w-6 h-6 text-emerald-400" />}
            {activeTab === 'calendar' && <Calendar className="w-6 h-6 text-blue-400" />}
            {activeTab === 'drive' && <FolderOpen className="w-6 h-6 text-amber-400" />}
            <div>
              <h2 className="text-lg font-extrabold text-slate-100">
                {currentApp.name || activeTab.toUpperCase()} Integration
              </h2>
              <p className="text-xs text-slate-400">
                {currentApp.connected
                  ? `Authenticated as: ${currentApp.display_name || currentApp.account || 'Authorized User'}`
                  : 'Service is currently disconnected. Click Connect to authorize in your browser.'}
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2">
            {!currentApp.connected ? (
              <McButton
                variant="cyan"
                size="md"
                onClick={() => handleConnect(activeTab === 'spotify' ? 'spotify' : 'google')}
                icon={<ExternalLink className="w-4 h-4" />}
              >
                CONNECT {currentApp.name?.toUpperCase() || activeTab.toUpperCase()}
              </McButton>
            ) : (
              <>
                <McButton
                  variant="stone"
                  size="sm"
                  onClick={() => handleTestConnection(activeTab)}
                >
                  TEST CONNECTION
                </McButton>
                <McButton
                  variant="cyan"
                  size="sm"
                  onClick={() => handleConnect(activeTab === 'spotify' ? 'spotify' : 'google')}
                >
                  RECONNECT
                </McButton>
                <McButton
                  variant="red"
                  size="sm"
                  onClick={() => handleDisconnect(activeTab === 'spotify' ? 'spotify' : 'google')}
                >
                  DISCONNECT
                </McButton>
              </>
            )}
          </div>
        </div>

        {/* Permissions Overview */}
        <div className="p-4 rounded-xl bg-midnight-950 border border-charcoal-800">
          <h4 className="text-xs font-bold text-slate-300 uppercase tracking-wider mb-2 flex items-center gap-1.5">
            <Info className="w-3.5 h-3.5 text-cyan-400" /> Authorized Permissions & Scopes
          </h4>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-2 text-xs text-slate-400">
            {activeTab === 'gmail' && (
              <>
                <div className="flex items-center gap-2">
                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" /> Read inbox & search messages by query
                </div>
                <div className="flex items-center gap-2">
                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" /> Compose drafts and draft replies
                </div>
                <div className="flex items-center gap-2">
                  <CheckCircle2 className="w-3.5 h-3.5 text-amber-400" /> Send emails (Requires explicit confirmation)
                </div>
                <div className="flex items-center gap-2">
                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" /> Archive & mark emails as read
                </div>
              </>
            )}
            {activeTab === 'spotify' && (
              <>
                <div className="flex items-center gap-2">
                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" /> Read currently playing track & artist
                </div>
                <div className="flex items-center gap-2">
                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" /> Remote playback control (Play, Pause, Skip)
                </div>
                <div className="flex items-center gap-2">
                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" /> Search tracks, albums, and playlists
                </div>
                <div className="flex items-center gap-2">
                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" /> View active playback devices
                </div>
              </>
            )}
            {activeTab === 'calendar' && (
              <>
                <div className="flex items-center gap-2">
                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" /> View daily schedules & upcoming meetings
                </div>
                <div className="flex items-center gap-2">
                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" /> Create calendar events via voice command
                </div>
                <div className="flex items-center gap-2">
                  <CheckCircle2 className="w-3.5 h-3.5 text-amber-400" /> Delete events (Requires confirmation)
                </div>
                <div className="flex items-center gap-2">
                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" /> Morning agenda summaries
                </div>
              </>
            )}
            {activeTab === 'drive' && (
              <>
                <div className="flex items-center gap-2">
                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" /> Search documents, presentations, and PDFs
                </div>
                <div className="flex items-center gap-2">
                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" /> Read supported document content
                </div>
                <div className="flex items-center gap-2">
                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" /> Organize files & folders
                </div>
                <div className="flex items-center gap-2">
                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" /> Safe approved uploads
                </div>
              </>
            )}
          </div>
        </div>

        {/* TAB WORKSPACES */}

        {/* 1. GMAIL WORKSPACE */}
        {activeTab === 'gmail' && (
          <div className="space-y-6">
            {/* Search & Inbox Bar */}
            <div className="flex flex-col md:flex-row gap-3">
              <div className="flex-1 relative">
                <Search className="w-4 h-4 absolute left-3 top-3 text-slate-400" />
                <input
                  type="text"
                  placeholder="Search emails by sender, subject, or keyword (e.g. from:college, is:unread)..."
                  value={gmailSearchQuery}
                  onChange={(e) => setGmailSearchQuery(e.target.value)}
                  onKeyDown={(e) => e.key === 'Enter' && loadGmailInbox()}
                  className="w-full pl-9 pr-4 py-2 bg-midnight-950 border border-charcoal-700 rounded-lg text-xs text-slate-200 focus:outline-none focus:border-cyan-500"
                />
              </div>
              <button
                onClick={loadGmailInbox}
                disabled={gmailLoading}
                className="px-4 py-2 bg-charcoal-800 hover:bg-charcoal-700 text-slate-200 text-xs font-semibold rounded-lg border border-charcoal-600 transition"
              >
                {gmailLoading ? 'Fetching...' : 'Fetch Emails'}
              </button>
              <button
                onClick={handleSummarizeEmails}
                className="px-4 py-2 bg-gradient-to-r from-purple-600 to-indigo-600 hover:from-purple-500 hover:to-indigo-500 text-white text-xs font-bold rounded-lg shadow-md flex items-center gap-1.5 transition"
              >
                <Sparkles className="w-3.5 h-3.5" />
                Summarize Inbox
              </button>
            </div>

            {/* Email Summary Box */}
            {emailSummary && (
              <div className="p-4 rounded-xl bg-purple-950/30 border border-purple-500/30 space-y-2">
                <h4 className="text-xs font-bold text-purple-300 flex items-center gap-1.5">
                  <Sparkles className="w-3.5 h-3.5 text-purple-400" /> Local AI Email Summary
                </h4>
                <p className="text-xs text-slate-300 whitespace-pre-line leading-relaxed font-sans">{emailSummary}</p>
              </div>
            )}

            {/* Messages List & Compose Split */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Inbox Messages */}
              <div className="space-y-3">
                <h3 className="text-xs font-bold text-slate-300 uppercase tracking-wider">Inbox Messages</h3>
                <div className="space-y-2 max-h-80 overflow-y-auto pr-1">
                  {gmailMessages.length === 0 ? (
                    <div className="p-6 text-center text-xs text-slate-500 border border-dashed border-charcoal-800 rounded-xl">
                      No emails fetched yet. Click "Fetch Emails" or tell Goku "check my latest emails".
                    </div>
                  ) : (
                    gmailMessages.map((msg) => (
                      <div
                        key={msg.id}
                        className="p-3 rounded-lg bg-midnight-950 border border-charcoal-800 hover:border-charcoal-700 transition"
                      >
                        <div className="flex items-center justify-between text-[11px] text-slate-400 mb-1">
                          <span className="font-semibold text-slate-200 truncate max-w-[200px]">{msg.from}</span>
                          <span className="text-[10px]">{msg.date}</span>
                        </div>
                        <h4 className="text-xs font-bold text-cyan-400 truncate mb-1">{msg.subject}</h4>
                        <p className="text-[11px] text-slate-400 line-clamp-2">{msg.snippet}</p>
                      </div>
                    ))
                  )}
                </div>
              </div>

              {/* Compose & Send Draft */}
              <div className="p-4 rounded-xl bg-midnight-950 border border-charcoal-800 space-y-3">
                <h3 className="text-xs font-bold text-slate-300 uppercase tracking-wider flex items-center justify-between">
                  <span>Compose / Draft Email</span>
                  <span className="text-[10px] text-amber-400 font-normal">Requires User Confirmation to Send</span>
                </h3>

                <input
                  type="email"
                  placeholder="Recipient (e.g. professor@college.edu)"
                  value={draftTo}
                  onChange={(e) => setDraftTo(e.target.value)}
                  className="w-full px-3 py-1.5 bg-midnight-900 border border-charcoal-700 rounded-lg text-xs text-slate-200 focus:outline-none focus:border-cyan-500"
                />

                <input
                  type="text"
                  placeholder="Subject"
                  value={draftSubject}
                  onChange={(e) => setDraftSubject(e.target.value)}
                  className="w-full px-3 py-1.5 bg-midnight-900 border border-charcoal-700 rounded-lg text-xs text-slate-200 focus:outline-none focus:border-cyan-500"
                />

                <textarea
                  rows={4}
                  placeholder="Write your email body or speak: 'Draft a reply saying I will attend the meeting'..."
                  value={draftBody}
                  onChange={(e) => setDraftBody(e.target.value)}
                  className="w-full px-3 py-2 bg-midnight-900 border border-charcoal-700 rounded-lg text-xs text-slate-200 focus:outline-none focus:border-cyan-500 resize-none"
                />

                <div className="flex justify-end gap-2 pt-1">
                  <button
                    onClick={handleCreateDraft}
                    className="px-3.5 py-1.5 rounded-lg text-xs font-semibold bg-charcoal-800 hover:bg-charcoal-700 text-slate-200 border border-charcoal-600 transition"
                  >
                    Save as Draft
                  </button>
                  <button
                    onClick={handleSendEmailPrompt}
                    className="px-4 py-1.5 rounded-lg text-xs font-bold bg-emerald-600 hover:bg-emerald-500 text-white shadow-md flex items-center gap-1.5 transition"
                  >
                    <Send className="w-3.5 h-3.5" /> Send with Confirmation
                  </button>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* 2. SPOTIFY WORKSPACE */}
        {activeTab === 'spotify' && (
          <div className="space-y-6">
            {/* Now Playing Widget */}
            <div className="p-5 rounded-2xl bg-midnight-950 border border-charcoal-800 flex flex-col md:flex-row items-center justify-between gap-6">
              <div className="flex items-center space-x-4">
                <div className="w-16 h-16 rounded-xl bg-charcoal-800 border border-charcoal-700 overflow-hidden flex items-center justify-center">
                  {nowPlaying?.album_art ? (
                    <img src={nowPlaying.album_art} alt="Album" className="w-full h-full object-cover" />
                  ) : (
                    <Music className="w-8 h-8 text-emerald-400" />
                  )}
                </div>
                <div>
                  <div className="flex items-center gap-2">
                    <span className="text-[10px] px-2 py-0.5 rounded-full bg-emerald-500/10 text-emerald-400 border border-emerald-500/30 font-semibold">
                      {nowPlaying?.is_playing ? 'Playing Now' : 'Paused / Idle'}
                    </span>
                    <span className="text-[10px] text-slate-500">{nowPlaying?.device_name || 'No Active Device'}</span>
                  </div>
                  <h3 className="text-base font-bold text-slate-100 mt-1">
                    {nowPlaying?.track_name || 'No song currently playing'}
                  </h3>
                  <p className="text-xs text-slate-400">{nowPlaying?.artist_string || 'Search or ask Goku to play music'}</p>
                </div>
              </div>

              {/* Playback Controls */}
              <div className="flex items-center gap-3">
                <button
                  onClick={() => handleSpotifyPlayback('skip_prev')}
                  className="p-2.5 rounded-lg bg-charcoal-800 hover:bg-charcoal-700 text-slate-300 transition"
                  title="Previous Track"
                >
                  <SkipBack className="w-4 h-4" />
                </button>
                <button
                  onClick={() => handleSpotifyPlayback(nowPlaying?.is_playing ? 'pause' : 'play')}
                  className="p-3.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white shadow-lg shadow-emerald-600/30 transition"
                  title={nowPlaying?.is_playing ? 'Pause' : 'Play'}
                >
                  {nowPlaying?.is_playing ? <Pause className="w-5 h-5" /> : <Play className="w-5 h-5 ml-0.5" />}
                </button>
                <button
                  onClick={() => handleSpotifyPlayback('skip_next')}
                  className="p-2.5 rounded-lg bg-charcoal-800 hover:bg-charcoal-700 text-slate-300 transition"
                  title="Next Track"
                >
                  <SkipForward className="w-4 h-4" />
                </button>
              </div>
            </div>

            {/* Track Search */}
            <div className="space-y-3">
              <div className="flex gap-3">
                <div className="flex-1 relative">
                  <Search className="w-4 h-4 absolute left-3 top-3 text-slate-400" />
                  <input
                    type="text"
                    placeholder="Search Spotify tracks or say: 'Goku, play Believer'..."
                    value={spotifySearchQuery}
                    onChange={(e) => setSpotifySearchQuery(e.target.value)}
                    onKeyDown={(e) => e.key === 'Enter' && handleSearchSpotify()}
                    className="w-full pl-9 pr-4 py-2 bg-midnight-950 border border-charcoal-700 rounded-lg text-xs text-slate-200 focus:outline-none focus:border-cyan-500"
                  />
                </div>
                <button
                  onClick={handleSearchSpotify}
                  className="px-4 py-2 bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-bold rounded-lg shadow-md transition"
                >
                  Search
                </button>
              </div>

              {/* Search Results Grid */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3 max-h-72 overflow-y-auto">
                {searchResults.map((tr) => (
                  <div
                    key={tr.uri}
                    className="p-3 rounded-lg bg-midnight-950 border border-charcoal-800 flex items-center justify-between hover:border-charcoal-700 transition"
                  >
                    <div className="flex items-center space-x-3 truncate">
                      {tr.image && <img src={tr.image} alt="" className="w-10 h-10 rounded object-cover" />}
                      <div className="truncate">
                        <h4 className="text-xs font-bold text-slate-200 truncate">{tr.name}</h4>
                        <p className="text-[11px] text-slate-400 truncate">{tr.artist_string}</p>
                      </div>
                    </div>
                    <button
                      onClick={() => handlePlaySelectedTrack(tr.uri, tr.name)}
                      className="p-2 rounded-lg bg-emerald-500/10 hover:bg-emerald-500/20 text-emerald-400 border border-emerald-500/30 transition ml-2"
                      title="Play Track"
                    >
                      <Play className="w-4 h-4" />
                    </button>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {/* 3. CALENDAR WORKSPACE */}
        {activeTab === 'calendar' && (
          <div className="space-y-6">
            <div className="flex items-center justify-between">
              <h3 className="text-xs font-bold text-slate-300 uppercase tracking-wider">Today's Schedule</h3>
              <button
                onClick={loadCalendarEvents}
                className="px-3 py-1.5 bg-charcoal-800 hover:bg-charcoal-700 text-slate-200 text-xs font-semibold rounded-lg border border-charcoal-600 transition"
              >
                Refresh Schedule
              </button>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Event Timeline */}
              <div className="space-y-2 max-h-80 overflow-y-auto pr-1">
                {calendarEvents.length === 0 ? (
                  <div className="p-6 text-center text-xs text-slate-500 border border-dashed border-charcoal-800 rounded-xl">
                    No events scheduled for today. Say "Goku, what is my schedule today?" or add a meeting.
                  </div>
                ) : (
                  calendarEvents.map((ev) => (
                    <div
                      key={ev.id}
                      className="p-3 rounded-lg bg-midnight-950 border border-charcoal-800 flex items-start justify-between"
                    >
                      <div>
                        <h4 className="text-xs font-bold text-blue-400">{ev.summary}</h4>
                        <p className="text-[11px] text-slate-400 mt-0.5">
                          {ev.start ? new Date(ev.start).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) : 'All Day'}
                          {ev.end ? ` - ${new Date(ev.end).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}` : ''}
                        </p>
                        {ev.location && <p className="text-[10px] text-slate-500 mt-0.5">📍 {ev.location}</p>}
                      </div>
                    </div>
                  ))
                )}
              </div>

              {/* Quick Add Event Form */}
              <div className="p-4 rounded-xl bg-midnight-950 border border-charcoal-800 space-y-3">
                <h3 className="text-xs font-bold text-slate-300 uppercase tracking-wider">Quick Schedule Event</h3>
                <input
                  type="text"
                  placeholder="Meeting Title (e.g. College Project Review)"
                  value={newMeetingSummary}
                  onChange={(e) => setNewMeetingSummary(e.target.value)}
                  className="w-full px-3 py-1.5 bg-midnight-900 border border-charcoal-700 rounded-lg text-xs text-slate-200 focus:outline-none focus:border-blue-500"
                />
                <input
                  type="datetime-local"
                  value={newMeetingTime}
                  onChange={(e) => setNewMeetingTime(e.target.value)}
                  className="w-full px-3 py-1.5 bg-midnight-900 border border-charcoal-700 rounded-lg text-xs text-slate-200 focus:outline-none focus:border-blue-500"
                />
                <button
                  onClick={handleCreateMeeting}
                  className="w-full py-2 bg-blue-600 hover:bg-blue-500 text-white text-xs font-bold rounded-lg shadow-md transition"
                >
                  Schedule Event
                </button>
              </div>
            </div>
          </div>
        )}

        {/* 4. GOOGLE DRIVE WORKSPACE */}
        {activeTab === 'drive' && (
          <div className="space-y-6">
            <div className="flex gap-3">
              <div className="flex-1 relative">
                <Search className="w-4 h-4 absolute left-3 top-3 text-slate-400" />
                <input
                  type="text"
                  placeholder="Search Drive for PDFs, presentations, documents (e.g. 'project presentation', 'invoices')..."
                  value={driveSearchQuery}
                  onChange={(e) => setDriveSearchQuery(e.target.value)}
                  onKeyDown={(e) => e.key === 'Enter' && handleDriveSearch()}
                  className="w-full pl-9 pr-4 py-2 bg-midnight-950 border border-charcoal-700 rounded-lg text-xs text-slate-200 focus:outline-none focus:border-cyan-500"
                />
              </div>
              <button
                onClick={handleDriveSearch}
                className="px-4 py-2 bg-amber-600 hover:bg-amber-500 text-white text-xs font-bold rounded-lg shadow-md transition"
              >
                Search Drive
              </button>
            </div>

            {/* Document Preview or List */}
            {viewingFileContent ? (
              <div className="p-4 rounded-xl bg-midnight-950 border border-charcoal-800 space-y-2">
                <div className="flex items-center justify-between border-b border-charcoal-800 pb-2">
                  <h4 className="text-xs font-bold text-amber-400">📄 {viewingFileContent.name}</h4>
                  <button
                    onClick={() => setViewingFileContent(null)}
                    className="text-xs text-slate-400 hover:text-slate-200"
                  >
                    Close Preview
                  </button>
                </div>
                <div className="max-h-72 overflow-y-auto text-xs text-slate-300 font-mono whitespace-pre-wrap p-2 bg-midnight-900 rounded">
                  {viewingFileContent.content}
                </div>
              </div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3 max-h-80 overflow-y-auto">
                {driveFiles.length === 0 ? (
                  <div className="col-span-2 p-6 text-center text-xs text-slate-500 border border-dashed border-charcoal-800 rounded-xl">
                    Search files or speak: "Goku, find my latest project presentation" or "Search my Drive for invoices".
                  </div>
                ) : (
                  driveFiles.map((file) => (
                    <div
                      key={file.id}
                      className="p-3 rounded-lg bg-midnight-950 border border-charcoal-800 flex items-center justify-between hover:border-charcoal-700 transition"
                    >
                      <div className="truncate pr-2">
                        <h4 className="text-xs font-bold text-slate-200 truncate">{file.name}</h4>
                        <p className="text-[10px] text-slate-400 mt-0.5">{file.mimeType}</p>
                      </div>
                      <button
                        onClick={() => handleReadDriveFile(file.id, file.name)}
                        className="px-2.5 py-1 rounded bg-charcoal-800 hover:bg-charcoal-700 text-slate-300 text-[11px] font-semibold border border-charcoal-600 transition"
                      >
                        Read
                      </button>
                    </div>
                  ))
                )}
              </div>
            )}
          </div>
        )}
      </div>

      {/* Voice Command Reference Cards */}
      <div className="p-5 rounded-2xl bg-midnight-900 border border-charcoal-700">
        <h3 className="text-xs font-bold text-slate-300 uppercase tracking-wider mb-3 flex items-center gap-1.5">
          <Sparkles className="w-3.5 h-3.5 text-amber-400" /> Supported Goku Voice Commands
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-3 text-xs">
          <div className="p-3 rounded-lg bg-midnight-950 border border-charcoal-800">
            <span className="font-bold text-rose-400">Gmail:</span>
            <p className="text-slate-400 mt-1">"Goku, check my latest emails."</p>
            <p className="text-slate-400">"Read my latest email from college."</p>
            <p className="text-slate-400">"Summarize today's important emails."</p>
          </div>
          <div className="p-3 rounded-lg bg-midnight-950 border border-charcoal-800">
            <span className="font-bold text-emerald-400">Spotify:</span>
            <p className="text-slate-400 mt-1">"Goku, play Believer."</p>
            <p className="text-slate-400">"Play my workout playlist."</p>
            <p className="text-slate-400">"Pause Spotify / What's playing?"</p>
          </div>
          <div className="p-3 rounded-lg bg-midnight-950 border border-charcoal-800">
            <span className="font-bold text-blue-400">Calendar:</span>
            <p className="text-slate-400 mt-1">"What is my schedule today?"</p>
            <p className="text-slate-400">"Add a meeting tomorrow at 10 AM."</p>
            <p className="text-slate-400">"Remind me about my next meeting."</p>
          </div>
          <div className="p-3 rounded-lg bg-midnight-950 border border-charcoal-800">
            <span className="font-bold text-amber-400">Drive:</span>
            <p className="text-slate-400 mt-1">"Find my latest project presentation."</p>
            <p className="text-slate-400">"Search my Drive for invoices."</p>
            <p className="text-slate-400">"Upload this PDF to project folder."</p>
          </div>
        </div>
      </div>

      {/* Confirmation Modal */}
      {confirmModal.isOpen && (
        <div className="fixed inset-0 z-50 bg-black/70 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="max-w-md w-full bg-midnight-900 border border-charcoal-700 rounded-2xl p-6 shadow-2xl space-y-4">
            <div className="flex items-center space-x-3 text-amber-400">
              <AlertTriangle className="w-6 h-6" />
              <h3 className="text-base font-bold text-slate-100">{confirmModal.title}</h3>
            </div>
            <p className="text-xs text-slate-300 leading-relaxed">{confirmModal.description}</p>
            <div className="flex justify-end gap-3 pt-2">
              <button
                onClick={() => setConfirmModal({ ...confirmModal, isOpen: false })}
                className="px-4 py-2 rounded-lg text-xs font-semibold bg-charcoal-800 hover:bg-charcoal-700 text-slate-300 border border-charcoal-600 transition"
              >
                Cancel
              </button>
              <button
                onClick={() => {
                  confirmModal.onConfirm();
                  setConfirmModal({ ...confirmModal, isOpen: false });
                }}
                className="px-4 py-2 rounded-lg text-xs font-bold bg-amber-600 hover:bg-amber-500 text-white shadow-md transition"
              >
                Confirm Action
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Credentials Modal / Setup Wizard */}
      {showCredsModal && (
        <div className="fixed inset-0 z-50 bg-black/75 flex items-center justify-center p-4 font-mono">
          <div className="max-w-xl w-full bg-[#5a3b1f] border-4 border-[#a87943] p-5 shadow-2xl space-y-4 max-h-[90vh] overflow-y-auto text-amber-100">
            <div className="flex items-center justify-between border-b-2 border-[#382412] pb-3">
              <div className="flex items-center space-x-2.5">
                <Key className="w-5 h-5 text-[#FFD700]" />
                <h3 className="text-xs font-black uppercase text-white tracking-wider">Configure OAuth Credentials</h3>
              </div>
              <button
                onClick={() => setShowCredsModal(false)}
                className="text-white hover:text-rose-400 text-sm font-black"
              >
                ✕
              </button>
            </div>

            <p className="text-xs text-amber-200 leading-relaxed font-sans">
              Google requires an official <strong>OAuth 2.0 Client ID</strong> created in Google Cloud Console.
              Credentials are encrypted using <strong>Windows DPAPI</strong> and stored exclusively on your machine.
            </p>

            <div className="flex gap-2">
              <McButton
                variant={credsService === 'google' ? 'cyan' : 'wood'}
                size="sm"
                className="flex-1"
                onClick={() => openCredsModal('google')}
              >
                GOOGLE (GMAIL, CALENDAR, DRIVE)
              </McButton>
              <McButton
                variant={credsService === 'spotify' ? 'green' : 'wood'}
                size="sm"
                className="flex-1"
                onClick={() => openCredsModal('spotify')}
              >
                SPOTIFY
              </McButton>
            </div>

            {/* Google Quick Setup Instructions */}
            {credsService === 'google' && (
              <div className="p-3 bg-[#452b14] border-2 border-[#2b180a] space-y-2 text-xs">
                <div className="flex items-center justify-between">
                  <span className="font-bold text-[#FFD700] flex items-center gap-1.5 uppercase text-[10px]">
                    <Info className="w-3.5 h-3.5 text-[#FFD700]" /> How to fix "Error 401: invalid_client":
                  </span>
                  <a
                    href="https://console.cloud.google.com/apis/credentials"
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex items-center gap-1 text-[10px] font-bold text-[#00CFFF] hover:underline"
                  >
                    Google Cloud Console <ExternalLink className="w-3 h-3" />
                  </a>
                </div>

                <ol className="list-decimal list-inside space-y-1 text-amber-100 text-[10px] leading-relaxed font-sans">
                  <li>In Google Cloud Console, select or create a project.</li>
                  <li>Enable <strong>Gmail API</strong>, <strong>Calendar API</strong>, and <strong>Drive API</strong>.</li>
                  <li>In <strong>OAuth consent screen</strong>, set to <strong>External</strong> and add your email under <strong>Test users</strong>.</li>
                  <li>In <strong>Credentials</strong>, click <strong>Create Credentials &rarr; OAuth client ID</strong>.</li>
                  <li>Set Application type to <strong>Web application</strong>.</li>
                </ol>

                {/* Redirect URI Box with 1-click copy */}
                <div className="pt-1">
                  <label className="text-[9px] uppercase font-bold text-amber-300 block mb-1">
                    Authorized redirect URI (Add this exact URL in Google Console):
                  </label>
                  <div className="flex items-center gap-2">
                    <input
                      type="text"
                      readOnly
                      value={REDIRECT_URI}
                      className="flex-1 px-2 py-1 bg-[#181a1d] border border-[#50545c] text-[#00CFFF] font-mono text-[10px] select-all outline-none"
                    />
                    <McButton
                      variant="wood"
                      size="sm"
                      onClick={copyRedirectUri}
                      icon={copiedRedirectUri ? <Check className="w-3 h-3 text-[#55AA33]" /> : <Copy className="w-3 h-3" />}
                    >
                      {copiedRedirectUri ? 'COPIED!' : 'COPY URI'}
                    </McButton>
                  </div>
                </div>
              </div>
            )}

            <div className="space-y-3">
              <div>
                <label className="text-[10px] font-bold uppercase text-amber-200 block mb-1">
                  {credsService === 'google' ? 'Google OAuth Client ID' : 'Spotify Client ID'}
                </label>
                <input
                  type="text"
                  placeholder={credsService === 'google' ? 'xxxx-xxxx.apps.googleusercontent.com' : 'Your Spotify Client ID'}
                  value={clientIdInput}
                  onChange={(e) => setClientIdInput(e.target.value)}
                  className="w-full px-2.5 py-1.5 bg-[#181a1d] border-2 border-[#50545c] text-white text-xs outline-none focus:border-[#55AA33] font-mono"
                />
              </div>

              {credsService === 'google' && (
                <div>
                  <label className="text-[10px] font-bold uppercase text-amber-200 block mb-1">Google Client Secret</label>
                  <input
                    type="password"
                    placeholder="GOCSPX-xxxx (from Google Cloud Credentials)"
                    value={clientSecretInput}
                    onChange={(e) => setClientSecretInput(e.target.value)}
                    className="w-full px-2.5 py-1.5 bg-[#181a1d] border-2 border-[#50545c] text-white text-xs outline-none focus:border-[#55AA33] font-mono"
                  />
                </div>
              )}
            </div>

            <div className="flex justify-end gap-2 pt-3 border-t-2 border-[#382412]">
              <McButton
                variant="stone"
                size="sm"
                onClick={() => setShowCredsModal(false)}
              >
                CANCEL
              </McButton>
              <McButton
                variant="green"
                size="md"
                onClick={handleSaveCredentials}
                icon={<Key className="w-3.5 h-3.5" />}
              >
                SAVE & CONNECT
              </McButton>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

