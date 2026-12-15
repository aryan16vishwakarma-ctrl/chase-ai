import React, { useEffect, useState } from 'react';
import { AppProvider, useApp } from './store/AppContext';
import { MinecraftThemeProvider } from './theme/minecraft/MinecraftThemeProvider';
import { Sidebar } from './components/Sidebar';
import { Header } from './components/Header';
import { PetModeWidget } from './components/PetModeWidget';
import { VoiceCommandOverlay } from './components/VoiceCommandOverlay';
import { MinecraftHotbar } from './components/minecraft/MinecraftHotbar';
import { MinecraftToastContainer } from './components/minecraft/MinecraftPanels';
import { CharacterRenderer } from './character/CharacterRenderer';
import { AssistantState, CharacterConfig } from './types';
import { DEFAULT_CHARACTER_CONFIG } from './character/CharacterConfig';

import { HomeDashboard } from './pages/HomeDashboard';
import { TalkToChase } from './pages/TalkToChase';
import { CharacterStudio } from './pages/CharacterStudio';
import { ConnectedApps } from './pages/ConnectedApps';
import { ComputerControl } from './pages/ComputerControl';
import { FileExplorer } from './pages/FileExplorer';
import { CompanyWorkspace } from './pages/CompanyWorkspace';
import { InvoiceManager } from './pages/InvoiceManager';
import { DocumentAssistant } from './pages/DocumentAssistant';
import { AutomationCenter } from './pages/AutomationCenter';
import { ConversationHistory } from './pages/ConversationHistory';
import { MemoryManager } from './pages/MemoryManager';
import { SettingsPage } from './pages/SettingsPage';

/**
 * Transparent Desktop Companion view rendered inside the Electron companion overlay window.
 * Shares the exact same skinview3d CHASE character rig, skin texture, and animations.
 */
const ElectronDesktopCompanionView: React.FC = () => {
  const [config, setConfig] = useState<CharacterConfig>(DEFAULT_CHARACTER_CONFIG);
  const [state, setState] = useState<AssistantState>('idle');
  const [facingAngle, setFacingAngle] = useState<number>(0);
  const [speech, setSpeech] = useState<string>('');
  const [isDragging, setIsDragging] = useState(false);

  useEffect(() => {
    document.documentElement.style.background = 'transparent';
    document.body.style.background = 'transparent';
    document.body.classList.remove('bg-[#141917]');

    const unsub = window.electronAPI?.onCompanionSync?.((payload) => {
      if (payload.config) setConfig(payload.config);
      if (payload.state) setState(payload.state as AssistantState);
      if (typeof payload.direction === 'number') {
        setFacingAngle(payload.direction > 0 ? 1.15 : payload.direction < 0 ? -1.15 : 0);
      }
      if (payload.speech) {
        setSpeech(payload.speech);
        setTimeout(() => setSpeech(''), 4000);
      }
    });

    return () => {
      unsub?.();
    };
  }, []);

  // Mouse drag across Windows desktop
  useEffect(() => {
    if (!isDragging) return;
    let lastX = 0;
    let lastY = 0;
    const onMove = (e: MouseEvent) => {
      if (lastX !== 0 || lastY !== 0) {
        window.electronAPI?.moveCompanionBy?.(e.screenX - lastX, e.screenY - lastY);
      }
      lastX = e.screenX;
      lastY = e.screenY;
    };
    const onUp = () => setIsDragging(false);
    window.addEventListener('mousemove', onMove);
    window.addEventListener('mouseup', onUp);
    return () => {
      window.removeEventListener('mousemove', onMove);
      window.removeEventListener('mouseup', onUp);
    };
  }, [isDragging]);

  return (
    <div
      className="h-screen w-screen bg-transparent flex flex-col items-center justify-end overflow-hidden select-none font-mc"
      onMouseDown={() => setIsDragging(true)}
    >
      {speech && (
        <div className="mb-1 px-2.5 py-1 bg-[#141917]/95 border-2 border-[#539C24] text-[11px] text-[#F5F5F5] max-w-[170px] text-center truncate shadow-lg">
          {speech}
        </div>
      )}
      <div className="w-full h-[85%] cursor-grab active:cursor-grabbing">
        <CharacterRenderer
          config={config}
          state={state}
          rotationAngle={facingAngle}
          zoomLevel={0.82}
          enableOrbit={false}
          showPedestal={false}
          transparentBackground={true}
          className="w-full h-full"
        />
      </div>
    </div>
  );
};

const AppContent: React.FC = () => {
  const { activePage, isPetMode, startVoiceCommand, isVoiceListening, stopVoiceCommand } = useApp();
  const [sidebarOpenMobile, setSidebarOpenMobile] = useState(false);

  useEffect(() => {
    const checkVoiceParam = () => {
      const params = new URLSearchParams(window.location.search);
      if (params.get('voice') === '1') {
        window.history.replaceState({}, document.title, window.location.pathname);
        setTimeout(() => startVoiceCommand(), 300);
      }
    };
    checkVoiceParam();
    window.addEventListener('popstate', checkVoiceParam);
    window.addEventListener('focus', checkVoiceParam);
    return () => {
      window.removeEventListener('popstate', checkVoiceParam);
      window.removeEventListener('focus', checkVoiceParam);
    };
  }, [startVoiceCommand]);

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.altKey && e.key.toLowerCase() === 'v') {
        e.preventDefault();
        if (isVoiceListening) stopVoiceCommand();
        else startVoiceCommand();
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [isVoiceListening, startVoiceCommand, stopVoiceCommand]);

  const renderActivePage = () => {
    switch (activePage) {
      case 'dashboard':
        return <HomeDashboard />;
      case 'talk':
        return <TalkToChase />;
      case 'studio':
        return <CharacterStudio />;
      case 'connected-apps':
        return <ConnectedApps />;
      case 'computer':
        return <ComputerControl />;
      case 'files':
        return <FileExplorer />;
      case 'company':
        return <CompanyWorkspace />;
      case 'invoices':
        return <InvoiceManager />;
      case 'documents':
        return <DocumentAssistant />;
      case 'automation':
        return <AutomationCenter />;
      case 'history':
        return <ConversationHistory />;
      case 'memory':
        return <MemoryManager />;
      case 'settings':
        return <SettingsPage />;
      default:
        return <HomeDashboard />;
    }
  };

  return (
    <div className="flex flex-col h-screen w-screen overflow-hidden bg-[#141917] font-mc text-[#F5F5F5] relative">
      <VoiceCommandOverlay />
      <MinecraftToastContainer />
      {isPetMode && <PetModeWidget />}

      {/* Full-Width Panoramic Minecraft Header */}
      <Header onToggleSidebar={() => setSidebarOpenMobile((p) => !p)} />

      {/* Middle Area: Sidebar + Active Page */}
      <div className="flex-1 flex min-h-0 overflow-hidden relative">
        {sidebarOpenMobile && (
          <div
            className="fixed inset-0 bg-black/60 z-20 lg:hidden"
            onClick={() => setSidebarOpenMobile(false)}
          />
        )}
        <div
          className={`${
            sidebarOpenMobile ? 'fixed left-0 top-[84px] bottom-0 z-30 flex' : 'hidden lg:flex'
          } h-full`}
        >
          <Sidebar onNavigate={() => setSidebarOpenMobile(false)} />
        </div>

        <main key={activePage} className="flex-1 min-w-0 h-full overflow-hidden relative mc-page-enter">
          {renderActivePage()}
        </main>
      </div>

      {/* Docked 9-Slot Wooden Hotbar (never covers page content) */}
      <MinecraftHotbar />
    </div>
  );
};

export const App: React.FC = () => {
  const isCompanionMode =
    typeof window !== 'undefined' &&
    new URLSearchParams(window.location.search).get('mode') === 'companion';

  if (isCompanionMode) {
    return (
      <MinecraftThemeProvider>
        <ElectronDesktopCompanionView />
      </MinecraftThemeProvider>
    );
  }

  return (
    <MinecraftThemeProvider>
      <AppProvider>
        <AppContent />
      </AppProvider>
    </MinecraftThemeProvider>
  );
};

export default App;
