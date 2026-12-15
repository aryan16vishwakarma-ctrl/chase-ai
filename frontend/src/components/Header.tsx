import React from 'react';
import { useApp } from '../store/AppContext';
import { mcAudio } from '../utils/minecraftAudio';
import { PixelIcon } from './minecraft/PixelIcon';
import { MinecraftButton } from './minecraft/MinecraftButtons';
import { useMinecraftTheme } from '../theme/minecraft/MinecraftThemeProvider';

export const Header: React.FC<{ onToggleSidebar?: () => void }> = ({ onToggleSidebar }) => {
  const {
    isOnline,
    isVoiceListening,
    startVoiceCommand,
    stopVoiceCommand,
    isWakeWordActive,
    toggleWakeWord,
    isCompanionEnabled,
    toggleDesktopCompanion,
  } = useApp();
  const { pushToast } = useMinecraftTheme();

  const handleVoiceToggle = () => {
    if (isVoiceListening) {
      stopVoiceCommand();
    } else {
      startVoiceCommand();
    }
  };

  const handleCompanionToggle = async () => {
    mcAudio.playPop();
    await toggleDesktopCompanion();
    pushToast({
      title: !isCompanionEnabled ? 'Desktop Companion Enabled' : 'Desktop Companion Paused',
      subtitle: !isCompanionEnabled
        ? 'CHASE is active with synchronized 3D animation.'
        : 'Floating companion minimized.',
      variant: 'emerald',
    });
  };

  const handleMinimize = () => {
    mcAudio.playClick();
    if (window.electronAPI?.minimizeWindow) {
      window.electronAPI.minimizeWindow();
    } else {
      pushToast({ title: 'Window Control', subtitle: 'Minimize requires Electron desktop mode.', variant: 'info' });
    }
  };

  const handleMaximize = () => {
    mcAudio.playClick();
    if (window.electronAPI?.maximizeWindow) {
      window.electronAPI.maximizeWindow();
    } else if (document.fullscreenElement) {
      document.exitFullscreen().catch(() => {});
    } else {
      document.documentElement.requestFullscreen?.().catch(() => {});
    }
  };

  const handleClose = () => {
    mcAudio.playClick();
    if (window.electronAPI?.closeWindow) {
      window.electronAPI.closeWindow();
    } else {
      pushToast({ title: 'Browser Preview', subtitle: 'Close the browser tab or run Electron window.', variant: 'info' });
    }
  };

  return (
    <header className="shrink-0 z-30 font-mc select-none flex flex-col">
      {/* Main Panoramic Voxel Landscape Banner */}
      <div
        className="relative h-[74px] mc-header-panorama px-3 lg:px-5 flex items-center justify-between gap-3 overflow-hidden"
        style={{ WebkitAppRegion: 'drag' } as React.CSSProperties}
      >
        {/* Subtle readability scrim on left & right */}
        <div className="absolute inset-0 bg-gradient-to-r from-[#141917]/75 via-transparent to-[#141917]/80 pointer-events-none" />

        {/* LEFT SECTION: Pixel-art Creeper/Grass Icon + Large CHASE Logo + Subtitle */}
        <div
          className="relative z-10 flex items-center gap-3 min-w-0"
          style={{ WebkitAppRegion: 'no-drag' } as React.CSSProperties}
        >
          {onToggleSidebar && (
            <button
              type="button"
              onClick={() => {
                mcAudio.playClick();
                onToggleSidebar();
              }}
              className="lg:hidden w-9 h-9 mc-tex-stone-brick mc-border-stone-btn flex items-center justify-center"
              title="Toggle Navigation Menu"
            >
              <PixelIcon name="grass" size={20} />
            </button>
          )}

          <div className="w-12 h-12 bg-[#328C08] border-2 border-[#141917] shadow-[inset_2px_2px_0px_#92E72C,inset_-2px_-2px_0px_#193516,0_3px_0_#141917] flex items-center justify-center flex-shrink-0">
            <PixelIcon name="creeper" size={34} />
          </div>

          <div className="min-w-0 leading-tight">
            <div className="flex items-baseline gap-2.5">
              <h1 className="text-[30px] md:text-[38px] font-black tracking-wider text-[#F5F5F5] mc-shadow leading-none">
                CHASE
              </h1>
              <span className="hidden sm:inline-block px-1.5 py-0.5 bg-[#539C24] border border-[#92E72C] text-[11px] font-bold text-[#F5F5F5] mc-shadow-sm">
                v2.0
              </span>
            </div>
            <p className="text-[12px] md:text-[14px] text-[#92E72C] font-bold mc-shadow truncate mt-0.5">
              Your Personal Desktop Companion
            </p>
          </div>
        </div>

        {/* RIGHT SECTION: Voice Command, Mic Activity, Companion ON/OFF, Online/Offline, Window Controls */}
        <div
          className="relative z-10 flex items-center gap-2 flex-wrap justify-end"
          style={{ WebkitAppRegion: 'no-drag' } as React.CSSProperties}
        >
          {/* Voice Command Button + Mic Activity Indicator */}
          <MinecraftButton
            variant={isVoiceListening ? 'redstone' : 'diamond'}
            size="sm"
            pixelIcon="mic"
            onClick={handleVoiceToggle}
            title={isVoiceListening ? 'Stop Listening (Alt+V)' : 'Speak Voice Command (Alt+V)'}
          >
            <span className="hidden md:inline">
              {isVoiceListening ? 'LISTENING...' : 'VOICE COMMAND'}
            </span>
            <span
              className={`w-2.5 h-2.5 border border-[#141917] ${
                isVoiceListening
                  ? 'bg-[#92E72C] animate-pulse'
                  : isWakeWordActive
                  ? 'bg-[#00CDE8]'
                  : 'bg-[#252B29]'
              }`}
              title={isVoiceListening ? 'Microphone Active' : 'Microphone Standby'}
            />
          </MinecraftButton>

          {/* Wake Word Quick Toggle */}
          <MinecraftButton
            variant={isWakeWordActive ? 'grass' : 'stone'}
            size="sm"
            onClick={() => {
              mcAudio.playPop();
              toggleWakeWord();
            }}
            className="hidden sm:inline-flex"
            title="Toggle background 'Hey CHASE' wake word detection"
          >
            WAKE: {isWakeWordActive ? 'ON' : 'OFF'}
          </MinecraftButton>

          {/* Desktop Companion ON/OFF Control */}
          <MinecraftButton
            variant={isCompanionEnabled ? 'grass' : 'stone'}
            size="sm"
            pixelIcon="player"
            onClick={handleCompanionToggle}
            title="Toggle Floating Desktop Companion"
          >
            <span className="hidden xl:inline">COMPANION:</span>
            <span>{isCompanionEnabled ? 'ON' : 'OFF'}</span>
          </MinecraftButton>

          {/* Actual Online / Offline Status */}
          <div
            className={`px-2.5 py-1.5 border-2 border-[#141917] text-[12px] font-bold flex items-center gap-1.5 mc-shadow-sm ${
              isOnline ? 'bg-[#193516] text-[#92E72C]' : 'bg-[#451412] text-[#ff8580]'
            }`}
            title={isOnline ? 'Internet connection active' : 'Offline mode active'}
          >
            <span className={`w-2.5 h-2.5 border border-[#141917] ${isOnline ? 'bg-[#27C95B]' : 'bg-[#D82C26]'}`} />
            <span className="hidden sm:inline">{isOnline ? 'ONLINE' : 'OFFLINE'}</span>
          </div>

          {/* Electron Window Controls: Minimize / Maximize / Close */}
          <div className="flex items-center gap-1 ml-1">
            <button
              type="button"
              onClick={handleMinimize}
              aria-label="Minimize"
              title="Minimize Window"
              className="w-8 h-8 mc-tex-stone-brick mc-border-stone-btn flex items-center justify-center"
            >
              <PixelIcon name="minimize" size={14} />
            </button>
            <button
              type="button"
              onClick={handleMaximize}
              aria-label="Maximize"
              title="Maximize / Fullscreen Window"
              className="w-8 h-8 mc-tex-stone-brick mc-border-stone-btn flex items-center justify-center"
            >
              <PixelIcon name="maximize" size={14} />
            </button>
            <button
              type="button"
              onClick={handleClose}
              aria-label="Close"
              title="Close Window"
              className="w-8 h-8 bg-[#D82C26] border-2 border-[#141917] shadow-[inset_2px_2px_0px_#ff7873,inset_-2px_-2px_0px_#6b100d] flex items-center justify-center hover:brightness-110 active:translate-y-[1px]"
            >
              <PixelIcon name="close" size={14} />
            </button>
          </div>
        </div>
      </div>

      {/* Pixelated Grass-Block Border Along Bottom of Header */}
      <div className="h-2.5 w-full mc-tex-grass-side border-t-2 border-b-4 border-[#141917]" />
    </header>
  );
};
