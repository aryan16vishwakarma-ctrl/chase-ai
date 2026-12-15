import React, { useState, useEffect } from 'react';
import {
  Cpu,
  Shield,
  CheckCircle2,
  XCircle,
  AlertTriangle,
  History,
  Terminal,
  RefreshCw,
  Lock,
  Unlock,
} from 'lucide-react';
import { api } from '../services/api';
import { ActivityLog } from '../types';
import { mcAudio } from '../utils/minecraftAudio';
import { McButton } from '../components/minecraft/McButton';
import { McStonePanel } from '../components/minecraft/McStonePanel';
import { McBadge } from '../components/minecraft/McBadge';

export const AutomationCenter: React.FC = () => {
  const [logs, setLogs] = useState<ActivityLog[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [permissions, setPermissions] = useState<Record<string, boolean>>({
    app_launcher: true,
    volume_control: true,
    screenshot_capture: true,
    file_management: true,
    youtube_browser: true,
    music_player: true,
  });

  const loadLogs = async () => {
    setIsLoading(true);
    try {
      const data = await api.getActivityLogs();
      setLogs(data);
    } catch (e) {
      console.warn(e);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadLogs();
  }, []);

  const togglePermission = (key: string) => {
    mcAudio.playPop();
    setPermissions((prev) => ({ ...prev, [key]: !prev[key] }));
  };

  const permItems = [
    { key: 'app_launcher', label: 'App Launcher (CMD, Browser, Camera)', desc: 'Allows launching approved local applications' },
    { key: 'volume_control', label: 'Audio Volume Control', desc: 'Allows adjusting master sound levels and muting' },
    { key: 'screenshot_capture', label: 'Screen Capture', desc: 'Allows taking instant desktop screenshots' },
    { key: 'file_management', label: 'File & Chest Management', desc: 'Allows creating, reading, and organizing workspace files' },
    { key: 'youtube_browser', label: 'YouTube Automation', desc: 'Allows launching browser queries for videos' },
    { key: 'music_player', label: 'Local Music & Discs', desc: 'Allows scanning and playing local PC audio files' },
  ];

  return (
    <div className="p-5 space-y-5 max-w-7xl mx-auto overflow-y-auto max-h-[calc(100vh-3.5rem)] font-mono select-none">
      {/* Top Banner: Redstone Workshop Header */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3 bg-[#23252a] border-4 border-[#181a1d] p-3 shadow-md">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-[#a32222] border-2 border-t-[#e65c5c] border-l-[#e65c5c] border-b-[#5c1313] border-r-[#5c1313] flex items-center justify-center text-xl shadow">
            ⚡
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h2 className="text-sm font-black text-white uppercase tracking-wider">
                Redstone Automation & Security Circuits
              </h2>
              <McBadge variant="red">SANDBOX SECURE</McBadge>
            </div>
            <p className="text-[10px] text-slate-400">
              Manage assistant permissions and inspect real-time tool execution logs
            </p>
          </div>
        </div>

        <McButton
          variant="stone"
          size="sm"
          onClick={loadLogs}
          disabled={isLoading}
          icon={<RefreshCw className={`w-3.5 h-3.5 ${isLoading ? 'animate-spin' : ''}`} />}
        >
          REFRESH LOGS
        </McButton>
      </div>

      {/* Permissions Levers Grid */}
      <McStonePanel title="Redstone Repeater Levers (Tool Permissions)" icon="🎛️">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
          {permItems.map((item) => {
            const isEnabled = permissions[item.key] ?? false;
            return (
              <div
                key={item.key}
                onClick={() => togglePermission(item.key)}
                className={`p-3 border-2 cursor-pointer transition select-none flex items-center justify-between shadow ${
                  isEnabled
                    ? 'bg-[#292929] border-[#77dd44]'
                    : 'bg-[#1e2024] border-[#3b3f46] opacity-75'
                }`}
              >
                <div>
                  <h4 className="text-xs font-black text-white uppercase">{item.label}</h4>
                  <p className="text-[9px] text-slate-400 mt-0.5">{item.desc}</p>
                </div>
                <div
                  className={`px-2 py-1 text-[10px] font-black border uppercase ml-2 ${
                    isEnabled
                      ? 'bg-[#439b28] text-white border-[#77dd44]'
                      : 'bg-[#a32222] text-white border-[#e65c5c]'
                  }`}
                >
                  {isEnabled ? 'POWER: ON' : 'POWER: OFF'}
                </div>
              </div>
            );
          })}
        </div>
      </McStonePanel>

      {/* Audit Activity Logs: Minecraft Server Console View */}
      <McStonePanel
        title="Activity Log (Minecraft Console Audit)"
        subtitle={`${logs.length} logged actions recorded`}
        icon="📜"
      >
        {logs.length === 0 ? (
          <div className="text-center py-10 text-xs text-slate-400 border border-dashed border-[#3b3f46]">
            No activity logs recorded yet. Execute commands or ask GOKU to trigger tools.
          </div>
        ) : (
          <div className="bg-[#181a1d] border-2 border-[#50545c] p-3 max-h-96 overflow-y-auto space-y-2 font-mono text-xs">
            {logs.map((log, idx) => (
              <div key={idx} className="flex items-start justify-between border-b border-[#2b2e32] pb-1.5 gap-2">
                <div className="flex items-center gap-2 truncate">
                  <span className="text-[#00CFFF] text-[10px]">[{log.created_at || (log as any).timestamp || 'NOW'}]</span>
                  <span className="text-[#55AA33] font-bold uppercase">{log.action_type || 'TOOL'}</span>
                  <span className="text-slate-200 truncate">{log.description || (log as any).details || 'Completed'}</span>
                </div>
                <span
                  className={`text-[9px] font-bold px-1.5 py-0.2 border ${
                    log.status === 'success'
                      ? 'bg-[#1e4a13] text-[#77dd44] border-[#77dd44]'
                      : 'bg-[#5c1313] text-[#e65c5c] border-[#e65c5c]'
                  }`}
                >
                  {log.status?.toUpperCase() || 'OK'}
                </span>
              </div>
            ))}
          </div>
        )}
      </McStonePanel>
    </div>
  );
};
