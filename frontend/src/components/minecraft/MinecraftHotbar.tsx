import React, { useEffect, useState } from 'react';
import { useApp } from '../../store/AppContext';
import { mcAudio } from '../../utils/minecraftAudio';
import { PixelIcon, PixelIconName } from './PixelIcon';
import { MinecraftTooltip } from './MinecraftPanels';

export interface HotbarItem {
  id: number;
  route: string;
  subTab?: 'gmail' | 'spotify' | 'calendar' | 'drive';
  label: string;
  pixelIcon: PixelIconName;
}

const HOTBAR_SLOTS: HotbarItem[] = [
  { id: 1, route: 'dashboard', label: 'Dashboard', pixelIcon: 'grass' },
  { id: 2, route: 'talk', label: 'Talk to CHASE', pixelIcon: 'speech' },
  { id: 3, route: 'studio', label: 'Character Studio', pixelIcon: 'player' },
  { id: 4, route: 'files', label: 'File Explorer', pixelIcon: 'chest' },
  { id: 5, route: 'connected-apps', subTab: 'gmail', label: 'Gmail', pixelIcon: 'envelope' },
  { id: 6, route: 'connected-apps', subTab: 'spotify', label: 'Spotify', pixelIcon: 'disc' },
  { id: 7, route: 'invoices', label: 'Invoice Manager', pixelIcon: 'paper-emerald' },
  { id: 8, route: 'automation', label: 'Automation', pixelIcon: 'repeater' },
  { id: 9, route: 'settings', label: 'Settings', pixelIcon: 'gear' },
];

export const MinecraftHotbar: React.FC = () => {
  const { activePage, setActivePage, connectedAppsTab, setConnectedAppsTab } = useApp();
  const [selectedSlot, setSelectedSlot] = useState<number>(1);

  useEffect(() => {
    const match = HOTBAR_SLOTS.find((s) => {
      if (s.route === 'connected-apps' && activePage === 'connected-apps') {
        return s.subTab === connectedAppsTab;
      }
      return s.route === activePage;
    });
    if (match) setSelectedSlot(match.id);
  }, [activePage, connectedAppsTab]);

  const activateSlot = (slot: HotbarItem) => {
    mcAudio.playPop();
    setSelectedSlot(slot.id);
    if (slot.subTab) {
      setConnectedAppsTab(slot.subTab);
    }
    setActivePage(slot.route);
  };

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      const target = e.target as HTMLElement | null;
      if (
        target &&
        (target.tagName === 'INPUT' ||
          target.tagName === 'TEXTAREA' ||
          target.tagName === 'SELECT' ||
          target.isContentEditable)
      ) {
        return;
      }
      if (e.ctrlKey || e.metaKey || e.altKey) return;

      const keyNum = parseInt(e.key, 10);
      if (keyNum >= 1 && keyNum <= 9) {
        const slot = HOTBAR_SLOTS.find((s) => s.id === keyNum);
        if (slot) {
          e.preventDefault();
          activateSlot(slot);
        }
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [setActivePage, setConnectedAppsTab]);

  return (
    <footer className="shrink-0 bg-[#141917] border-t-4 border-[#252B29] py-1.5 px-3 flex items-center justify-center z-30 select-none font-mc">
      <div className="mc-tex-oak mc-border-wood p-1.5 flex items-center gap-1.5 shadow-[0_4px_14px_rgba(0,0,0,0.85)] overflow-x-auto max-w-full">
        {HOTBAR_SLOTS.map((slot) => {
          const isSelected = selectedSlot === slot.id;
          return (
            <MinecraftTooltip key={slot.id} text={`[${slot.id}] ${slot.label}`}>
              <button
                type="button"
                onClick={() => activateSlot(slot)}
                aria-label={`${slot.label} (Key ${slot.id})`}
                className={`relative w-11 h-11 md:w-12 md:h-12 flex items-center justify-center transition-transform duration-100 active:translate-y-[1px] ${
                  isSelected
                    ? 'bg-[#328C08]/75 border-2 border-[#92E72C] shadow-[inset_2px_2px_0px_#92E72C,-0px_-0px_0px_#141917] -translate-y-0.5'
                    : 'mc-tex-inventory-slot border-2 border-[#141917] hover:brightness-110'
                }`}
              >
                <PixelIcon name={slot.pixelIcon} size={26} />
                <span className="absolute top-0.5 left-1 text-[10px] font-bold text-[#F5F5F5] mc-shadow-sm leading-none">
                  {slot.id}
                </span>
              </button>
            </MinecraftTooltip>
          );
        })}
      </div>
    </footer>
  );
};
