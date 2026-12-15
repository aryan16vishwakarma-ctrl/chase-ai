import React, { useState, useEffect } from 'react';
import {
  Settings,
  Cpu,
  Sparkles,
  Volume2,
  HardDrive,
  CheckCircle2,
  AlertCircle,
  Save,
  RotateCcw,
  Download,
  Wifi,
  ExternalLink,
} from 'lucide-react';
import { api } from '../services/api';
import { useApp } from '../store/AppContext';
import { HardwareInfo } from '../types';
import { mcAudio } from '../utils/minecraftAudio';
import { McButton } from '../components/minecraft/McButton';
import { McStonePanel } from '../components/minecraft/McStonePanel';
import { McWoodPanel } from '../components/minecraft/McWoodPanel';
import { McBadge } from '../components/minecraft/McBadge';

export const SettingsPage: React.FC = () => {
  const { aiStatus, refreshSystemStatus, isPetMode, setIsPetMode } = useApp();

  const [settings, setSettings] = useState<Record<string, any>>({
    ai_model: 'qwen2.5:3b',
    ai_temperature: 0.7,
    ai_max_tokens: 1024,
    ollama_host: 'http://127.0.0.1:11434',
    voice_enabled: true,
    voice_rate: 1.0,
    voice_pitch: 1.0,
    wake_word_enabled: true,
    wake_word_phrase: 'Hey Goku',
    push_to_talk_key: 'Space',
    always_on_top: true,
    character_size: 1.0,
    startup_with_windows: false,
    storage_directory: '',
  });

  const [hardware, setHardware] = useState<HardwareInfo | null>(null);
  const [modelToPull, setModelToPull] = useState('qwen2.5:3b');
  const [isPulling, setIsPulling] = useState(false);
  const [statusMsg, setStatusMsg] = useState<{ text: string; success: boolean } | null>(null);

  const showStatus = (text: string, success: boolean) => {
    setStatusMsg({ text, success });
    setTimeout(() => setStatusMsg(null), 3000);
  };

  const loadData = async () => {
    try {
      const [settData, hwData] = await Promise.all([
        api.getSettings(),
        api.getHardware(),
      ]);
      setSettings(settData);
      setHardware(hwData);
    } catch (e: any) {
      showStatus(e.message, false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleSaveSettings = async (e: React.FormEvent) => {
    e.preventDefault();
    mcAudio.playClick();
    try {
      await api.updateSettings(settings);
      mcAudio.playLevelUp();
      showStatus('Options and settings saved!', true);
      refreshSystemStatus();
    } catch (e: any) {
      showStatus(e.message, false);
    }
  };

  const handleTestOllama = async () => {
    mcAudio.playClick();
    try {
      const health = await api.getAiStatus();
      if (health.status === 'online') {
        mcAudio.playLevelUp();
        showStatus(`Connected to Ollama! Latency: ${health.latency_ms}ms (${health.count} models)`, true);
      } else {
        showStatus('Ollama is offline. Start Ollama to connect.', false);
      }
    } catch (e: any) {
      showStatus(e.message, false);
    }
  };

  return (
    <div className="p-5 space-y-5 max-w-7xl mx-auto overflow-y-auto max-h-[calc(100vh-3.5rem)] font-mono select-none">
      {/* Top Banner: Minecraft Options Title */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3 bg-[#23252a] border-4 border-[#181a1d] p-3 shadow-md">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-[#4a4f56] border-2 border-t-[#767e88] border-l-[#767e88] border-b-[#2b2e32] border-r-[#2b2e32] flex items-center justify-center text-xl shadow">
            ⚙️
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h2 className="text-sm font-black text-white uppercase tracking-wider">
                Game Options & Assistant Configuration
              </h2>
              <McBadge variant="stone">MINECRAFT v2.0</McBadge>
            </div>
            <p className="text-[10px] text-slate-400">
              Tune local AI engine, audio speech rate, wake word, and desktop companion options
            </p>
          </div>
        </div>

        {statusMsg && (
          <div
            className={`px-3 py-1.5 text-xs font-bold flex items-center gap-2 border-2 ${
              statusMsg.success
                ? 'bg-[#181a1d] border-[#439b28] text-[#55AA33]'
                : 'bg-[#181a1d] border-[#a32222] text-[#e65c5c]'
            }`}
          >
            {statusMsg.success ? <CheckCircle2 className="w-3.5 h-3.5" /> : <AlertCircle className="w-3.5 h-3.5" />}
            <span>{statusMsg.text}</span>
          </div>
        )}
      </div>

      <form onSubmit={handleSaveSettings} className="space-y-5">
        {/* HARDWARE TELEMETRY */}
        {hardware && (
          <McStonePanel title="Detected PC Hardware & Recommended Brain" icon="💻">
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs">
              <div className="p-3 bg-[#1e2024] border-2 border-[#3b3f46]">
                <span className="text-[10px] font-bold text-slate-400 uppercase block">RAM MEMORY</span>
                <span className="text-base font-black text-white mt-1 block">
                  {hardware.total_ram_gb} GB TOTAL
                </span>
                <span className="text-[9px] text-[#00CFFF]">{hardware.available_ram_gb} GB Available</span>
              </div>

              <div className="p-3 bg-[#1e2024] border-2 border-[#3b3f46]">
                <span className="text-[10px] font-bold text-slate-400 uppercase block">PROCESSOR</span>
                <span className="text-sm font-black text-white mt-1 block truncate">
                  {hardware.cpu_cores} Cores / {hardware.cpu_threads} Threads
                </span>
                <span className="text-[9px] text-slate-400">{hardware.os}</span>
              </div>

              <div className="p-3 bg-[#1e2024] border-2 border-[#55AA33]">
                <span className="text-[10px] font-bold text-[#55AA33] uppercase block">RECOMMENDED MODEL</span>
                <span className="text-base font-black text-[#55AA33] mt-1 block font-mono">
                  {hardware.recommended_model}
                </span>
                <span className="text-[9px] text-slate-400">{hardware.model_note}</span>
              </div>
            </div>
          </McStonePanel>
        )}

        {/* LOCAL AI ENGINE CONFIG */}
        <McStonePanel
          title="Local AI Brain Engine (Ollama)"
          icon="🧠"
          headerAction={
            <McButton variant="cyan" size="sm" type="button" onClick={handleTestOllama}>
              TEST CONNECTION
            </McButton>
          }
        >
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
            <div>
              <label className="text-[10px] font-bold uppercase text-slate-300 block mb-1">
                Active Ollama Model
              </label>
              <select
                value={settings.ai_model || 'qwen2.5:3b'}
                onChange={(e) => setSettings({ ...settings, ai_model: e.target.value })}
                className="w-full bg-[#181a1d] border-2 border-[#50545c] text-white text-xs px-2.5 py-1.5 outline-none focus:border-[#55AA33]"
              >
                <option value="qwen2.5:3b">qwen2.5:3b (Recommended 3B)</option>
                <option value="qwen2.5:1.5b">qwen2.5:1.5b (Fast 1.5B)</option>
                <option value="qwen2.5:7b">qwen2.5:7b (Deep Reasoning 7B)</option>
                <option value="llama3.2:3b">llama3.2:3b</option>
                <option value="local-fallback">Built-in Local Brain (No Ollama)</option>
              </select>
            </div>

            <div>
              <label className="text-[10px] font-bold uppercase text-slate-300 block mb-1">
                Ollama Host URL
              </label>
              <input
                type="text"
                value={settings.ollama_host || 'http://127.0.0.1:11434'}
                onChange={(e) => setSettings({ ...settings, ollama_host: e.target.value })}
                className="w-full bg-[#181a1d] border-2 border-[#50545c] text-white text-xs px-2.5 py-1.5 outline-none focus:border-[#55AA33]"
              />
            </div>
          </div>
        </McStonePanel>

        {/* AUDIO & VOICE SETTINGS */}
        <McWoodPanel title="Voice Tuning & Wake-Word Detection" icon="🎙️">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs font-mono">
            <div>
              <label className="text-[10px] font-bold uppercase text-amber-100 block mb-1">
                Wake-Word Trigger Phrase
              </label>
              <input
                type="text"
                value={settings.wake_word_phrase || 'Hey Goku'}
                onChange={(e) => setSettings({ ...settings, wake_word_phrase: e.target.value })}
                className="w-full bg-[#181a1d] border-2 border-[#50545c] text-white text-xs px-2.5 py-1.5 outline-none focus:border-[#55AA33]"
              />
              <span className="text-[9px] text-amber-200/80 block mt-1">
                GOKU continuously listens for this phrase in background
              </span>
            </div>

            <div>
              <label className="text-[10px] font-bold uppercase text-amber-100 block mb-1">
                Push-to-Talk Hotkey
              </label>
              <div className="w-full bg-[#181a1d] border-2 border-[#50545c] text-white text-xs px-2.5 py-1.5">
                Alt + V (Global Windows Shortcut)
              </div>
              <span className="text-[9px] text-amber-200/80 block mt-1">
                Press Alt + V anywhere in Windows to speak to GOKU
              </span>
            </div>
          </div>
        </McWoodPanel>

        {/* Save Options Footer */}
        <div className="flex justify-end pt-2">
          <McButton variant="green" size="lg" type="submit" icon={<Save className="w-4 h-4" />}>
            DONE (SAVE OPTIONS)
          </McButton>
        </div>
      </form>
    </div>
  );
};
