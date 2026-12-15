import React, { useState, useEffect } from 'react';
import { api } from '../services/api';
import { useApp } from '../store/AppContext';
import { mcAudio } from '../utils/minecraftAudio';
import { useMinecraftTheme } from '../theme/minecraft/MinecraftThemeProvider';
import { MinecraftButton } from '../components/minecraft/MinecraftButtons';
import { MinecraftPanel, GrassPanelHeader } from '../components/minecraft/MinecraftPanels';
import { PixelInput } from '../components/minecraft/MinecraftForms';
import { PixelIcon, PixelIconName } from '../components/minecraft/PixelIcon';
import { McBadge } from '../components/minecraft/McBadge';

export const ComputerControl: React.FC = () => {
  const { setCharacterState, setCurrentSpeechText } = useApp();
  const { pushToast } = useMinecraftTheme();

  const [screenshots, setScreenshots] = useState<any[]>([]);
  const [ytQuery, setYtQuery] = useState('');
  const [webQuery, setWebQuery] = useState('');
  const [customUrl, setCustomUrl] = useState('');
  const [musicTracks, setMusicTracks] = useState<any[]>([]);
  const [isScanningMusic, setIsScanningMusic] = useState(false);

  const loadScreenshots = async () => {
    try {
      const data = await api.listScreenshots();
      setScreenshots(data);
    } catch {}
  };

  useEffect(() => {
    loadScreenshots();
  }, []);

  const notify = (title: string, subtitle: string, ok: boolean) => {
    pushToast({ title, subtitle, variant: ok ? 'emerald' : 'redstone' });
  };

  const handleLaunchApp = async (appName: string, label: string) => {
    mcAudio.playClick();
    setCharacterState('interacting');
    setCurrentSpeechText(`Launching ${label}...`);
    try {
      const res = await api.launchApp(appName);
      if (res.success) {
        mcAudio.playLevelUp();
        setCharacterState('happy');
        notify('Application Launched', label, true);
      } else {
        setCharacterState('error');
        notify('Launch Failed', res.message, false);
      }
    } catch (e: any) {
      setCharacterState('error');
      notify('Launch Error', e.message, false);
    } finally {
      setTimeout(() => setCharacterState('idle'), 2500);
    }
  };

  const handleVolume = async (action: string) => {
    mcAudio.playClick();
    try {
      const res = await api.controlVolume(action);
      notify('Audio Control', res.message, res.success);
    } catch (e: any) {
      notify('Volume Error', e.message, false);
    }
  };

  const handleScreenshot = async () => {
    mcAudio.playClick();
    setCharacterState('interacting');
    try {
      const res = await api.takeScreenshot();
      if (res.success) {
        mcAudio.playLevelUp();
        setCharacterState('happy');
        notify('Screenshot Captured', res.filename, true);
        await loadScreenshots();
      } else {
        setCharacterState('error');
        notify('Capture Failed', res.message, false);
      }
    } catch (e: any) {
      setCharacterState('error');
      notify('Capture Error', e.message, false);
    } finally {
      setTimeout(() => setCharacterState('idle'), 2500);
    }
  };

  const loadMusic = async () => {
    setIsScanningMusic(true);
    mcAudio.playPop();
    try {
      const res = await api.listMusic();
      if (res.success) {
        setMusicTracks(res.tracks);
        notify('Music Scanner', `Found ${res.count} local tracks`, true);
      }
    } catch {}
    finally {
      setIsScanningMusic(false);
    }
  };

  const apps: Array<{ id: string; name: string; pixelIcon: PixelIconName; tag: string }> = [
    { id: 'terminal', name: 'Command Prompt', pixelIcon: 'computer', tag: 'CMD' },
    { id: 'powershell', name: 'PowerShell', pixelIcon: 'repeater', tag: 'PS' },
    { id: 'browser', name: 'Web Browser', pixelIcon: 'drive', tag: 'WEB' },
    { id: 'camera', name: 'Camera', pixelIcon: 'camera', tag: 'CAM' },
    { id: 'spotify', name: 'Spotify Music', pixelIcon: 'disc', tag: 'AUDIO' },
    { id: 'youtube', name: 'YouTube', pixelIcon: 'play', tag: 'VIDEO' },
    { id: 'calculator', name: 'Calculator', pixelIcon: 'paper-emerald', tag: 'CALC' },
    { id: 'taskmgr', name: 'Task Manager', pixelIcon: 'gear', tag: 'SYS' },
    { id: 'settings', name: 'Windows Settings', pixelIcon: 'lock', tag: 'CONF' },
  ];

  return (
    <div className="h-full overflow-y-auto mc-stone-bg p-4 lg:p-5 space-y-4 font-mc select-none">
      <GrassPanelHeader
        title="COMMAND BLOCK CENTER — COMPUTER CONTROL"
        subtitle="Allowlisted local system launchers, audio control, and screen capture"
        pixelIcon="computer"
        right={<McBadge variant="emerald">SANDBOX GUARDED</McBadge>}
      />

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
        <div className="lg:col-span-8">
          <MinecraftPanel title="Application Inventory Slots" pixelIcon="chest" surface="dark-stone">
            <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
              {apps.map((app) => (
                <button
                  key={app.id}
                  type="button"
                  onClick={() => handleLaunchApp(app.id, app.name)}
                  className="mc-tex-stone-brick mc-border-stone-btn p-3 flex flex-col items-center justify-center gap-2 text-center"
                >
                  <div className="w-11 h-11 mc-tex-inventory-slot border-2 border-[#141917] flex items-center justify-center">
                    <PixelIcon name={app.pixelIcon} size={26} />
                  </div>
                  <span className="text-[13px] font-bold text-[#F5F5F5] mc-shadow-sm truncate max-w-full">
                    {app.name}
                  </span>
                  <McBadge variant="cyan">{app.tag}</McBadge>
                </button>
              ))}
            </div>
          </MinecraftPanel>
        </div>

        <div className="lg:col-span-4 flex flex-col gap-4">
          <MinecraftPanel title="System Volume" pixelIcon="speaker" surface="oak" headerStyle="wood">
            <div className="grid grid-cols-3 gap-2">
              <MinecraftButton variant="wood" size="sm" onClick={() => handleVolume('down')}>
                - DOWN
              </MinecraftButton>
              <MinecraftButton variant="redstone" size="sm" onClick={() => handleVolume('mute')}>
                MUTE
              </MinecraftButton>
              <MinecraftButton variant="grass" size="sm" onClick={() => handleVolume('up')}>
                + UP
              </MinecraftButton>
            </div>
          </MinecraftPanel>

          <MinecraftPanel title="Screen Capture" pixelIcon="camera" surface="dark-stone">
            <div className="space-y-2.5">
              <MinecraftButton
                variant="grass"
                pixelIcon="camera"
                className="w-full"
                onClick={handleScreenshot}
              >
                TAKE SCREENSHOT
              </MinecraftButton>
              <p className="text-[12px] text-[#C6C6C6] text-center">
                {screenshots.length} screenshots stored locally
              </p>
            </div>
          </MinecraftPanel>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <MinecraftPanel title="YouTube Launcher" pixelIcon="play">
          <form
            onSubmit={async (e) => {
              e.preventDefault();
              if (!ytQuery.trim()) return;
              await api.searchYouTube(ytQuery.trim());
              notify('YouTube', `Searched: ${ytQuery}`, true);
              setYtQuery('');
            }}
            className="flex gap-2"
          >
            <PixelInput value={ytQuery} onChange={(e) => setYtQuery(e.target.value)} placeholder="Search YouTube..." />
            <MinecraftButton variant="redstone" type="submit" size="sm">GO</MinecraftButton>
          </form>
        </MinecraftPanel>

        <MinecraftPanel title="Web Search" pixelIcon="search">
          <form
            onSubmit={async (e) => {
              e.preventDefault();
              if (!webQuery.trim()) return;
              await api.webSearch(webQuery.trim());
              notify('Web Search', `Searching: ${webQuery}`, true);
              setWebQuery('');
            }}
            className="flex gap-2"
          >
            <PixelInput value={webQuery} onChange={(e) => setWebQuery(e.target.value)} placeholder="Search Google..." />
            <MinecraftButton variant="diamond" type="submit" size="sm">GO</MinecraftButton>
          </form>
        </MinecraftPanel>

        <MinecraftPanel title="Open Direct URL" pixelIcon="redstone-link">
          <form
            onSubmit={async (e) => {
              e.preventDefault();
              if (!customUrl.trim()) return;
              await api.openUrl(customUrl.trim());
              notify('Opened URL', customUrl, true);
              setCustomUrl('');
            }}
            className="flex gap-2"
          >
            <PixelInput value={customUrl} onChange={(e) => setCustomUrl(e.target.value)} placeholder="https://..." />
            <MinecraftButton variant="grass" type="submit" size="sm">OPEN</MinecraftButton>
          </form>
        </MinecraftPanel>
      </div>

      <MinecraftPanel
        title="Jukebox Local Music Discs"
        subtitle="Scans local PC Music folder for audio files"
        pixelIcon="disc"
        headerRight={
          <MinecraftButton variant="stone" size="sm" onClick={loadMusic} disabled={isScanningMusic}>
            {isScanningMusic ? 'SCANNING...' : 'SCAN DISCS'}
          </MinecraftButton>
        }
      >
        {musicTracks.length === 0 ? (
          <div className="text-center py-6 text-[#C6C6C6] text-[13px]">
            Click "SCAN DISCS" to scan your local Music directory.
          </div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-2.5">
            {musicTracks.map((track, idx) => (
              <div key={idx} className="bg-[#141917] border-2 border-[#686868] p-2.5 flex items-center justify-between gap-2">
                <div className="flex items-center gap-2 truncate">
                  <PixelIcon name="disc" size={18} />
                  <span className="text-[13px] text-[#F5F5F5] truncate">{track.title || track.filename}</span>
                </div>
                <MinecraftButton variant="grass" size="xs" pixelIcon="play" onClick={() => api.playMusicTrack(track.path)}>
                  PLAY
                </MinecraftButton>
              </div>
            ))}
          </div>
        )}
      </MinecraftPanel>
    </div>
  );
};
