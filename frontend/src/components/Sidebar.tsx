import React from 'react';
import { useApp } from '../store/AppContext';
import { mcAudio } from '../utils/minecraftAudio';
import { PixelIcon, PixelIconName } from './minecraft/PixelIcon';

interface SidebarProps {
  collapsed?: boolean;
  onNavigate?: () => void;
}

export const Sidebar: React.FC<SidebarProps> = ({ collapsed = false, onNavigate }) => {
  const { activePage, setActivePage, aiStatus, isOnline, telemetry } = useApp();

  const navItems: Array<{ id: string; label: string; pixelIcon: PixelIconName }> = [
    { id: 'dashboard', label: 'Dashboard', pixelIcon: 'grass' },
    { id: 'talk', label: 'Talk to CHASE', pixelIcon: 'speech' },
    { id: 'studio', label: 'Character Studio', pixelIcon: 'player' },
    { id: 'connected-apps', label: 'Connected Apps', pixelIcon: 'redstone-link' },
    { id: 'computer', label: 'Computer Control', pixelIcon: 'computer' },
    { id: 'files', label: 'File Explorer', pixelIcon: 'chest' },
    { id: 'company', label: 'Company CRM', pixelIcon: 'villager' },
    { id: 'invoices', label: 'Invoice Manager', pixelIcon: 'paper-emerald' },
    { id: 'documents', label: 'Document Assistant', pixelIcon: 'bookshelf' },
    { id: 'automation', label: 'Automation Center', pixelIcon: 'repeater' },
    { id: 'history', label: 'Chat History', pixelIcon: 'written-book' },
    { id: 'memory', label: 'Memory Manager', pixelIcon: 'enchanted-book' },
    { id: 'settings', label: 'Options / Settings', pixelIcon: 'gear' },
  ];

  const handleNavClick = (id: string) => {
    mcAudio.playClick();
    setActivePage(id);
    onNavigate?.();
  };

  const primaryModel = aiStatus?.installed_models?.[0] || 'Local Fallback';
  const ollamaOnline = aiStatus?.status === 'online';

  return (
    <aside
      className={`${
        collapsed ? 'hidden lg:flex' : 'flex'
      } w-60 lg:w-[19%] min-w-[215px] max-w-[275px] mc-tex-dark-stone border-r-4 border-[#141917] flex-col h-full select-none z-20 font-mc shrink-0`}
    >
      {/* Mossy Stone Top Cap */}
      <div className="px-3 py-2 mc-tex-mossy border-b-2 border-[#141917] flex items-center justify-between">
        <span className="text-[13px] font-bold text-[#F5F5F5] mc-shadow uppercase tracking-wider">
          NAVIGATION
        </span>
        <span className="text-[11px] px-1.5 py-0.5 bg-[#193516] border border-[#539C24] text-[#92E72C]">
          13 REALMS
        </span>
      </div>

      {/* Vertically Stacked Minecraft Stone Buttons */}
      <nav className="flex-1 overflow-y-auto p-2 space-y-1.5">
        {navItems.map((item) => {
          const isActive = activePage === item.id;
          return (
            <button
              key={item.id}
              type="button"
              onClick={() => handleNavClick(item.id)}
              className={`w-full flex items-center gap-2.5 px-2.5 py-2 text-left text-[14px] font-bold transition-transform duration-100 active:translate-y-[1px] select-none focus-visible:outline focus-visible:outline-2 focus-visible:outline-[#92E72C] ${
                isActive
                  ? 'mc-tex-grass-top text-[#F5F5F5] border-2 border-[#141917] shadow-[inset_2px_2px_0px_#92E72C,inset_-2px_-2px_0px_#193516] mc-shadow'
                  : 'mc-tex-stone-brick text-[#F5F5F5] border-2 border-[#141917] shadow-[inset_2px_2px_0px_#929997,inset_-2px_-2px_0px_#363c3a] hover:brightness-110 mc-shadow-sm'
              }`}
            >
              <PixelIcon name={item.pixelIcon} size={18} />
              <span className="truncate">{item.label}</span>
            </button>
          );
        })}
      </nav>

      {/* Bottom Actual Runtime Information (No Fake Hearts) */}
      <div className="p-2.5 bg-[#191d1c] border-t-4 border-[#141917] text-[12px] space-y-1.5">
        <div className="flex items-center justify-between">
          <span className="text-[#C6C6C6]">Local AI:</span>
          <span className={`font-bold ${ollamaOnline ? 'text-[#92E72C]' : 'text-[#EBC33F]'}`}>
            {ollamaOnline ? 'Ollama Active' : 'Local Engine'}
          </span>
        </div>
        <div className="flex items-center justify-between gap-2">
          <span className="text-[#C6C6C6]">Model:</span>
          <span className="text-[#00CDE8] font-bold truncate max-w-[125px]" title={primaryModel}>
            {primaryModel}
          </span>
        </div>
        <div className="flex items-center justify-between">
          <span className="text-[#C6C6C6]">Network:</span>
          <span className={`font-bold ${isOnline ? 'text-[#27C95B]' : 'text-[#D82C26]'}`}>
            {isOnline ? 'Online' : 'Offline'}
          </span>
        </div>
        {telemetry && (
          <div className="flex items-center justify-between pt-1 border-t border-[#252B29] text-[11px] text-[#C6C6C6]">
            <span>CPU {Math.round(telemetry.cpu_usage)}%</span>
            <span>RAM {Math.round(telemetry.ram_usage_percent)}%</span>
            <span>v2.0</span>
          </div>
        )}
      </div>
    </aside>
  );
};
