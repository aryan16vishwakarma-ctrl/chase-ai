import React, { useState } from 'react';
import { PixelIcon, PixelIconName } from './PixelIcon';
import { useMinecraftTheme } from '../../theme/minecraft/MinecraftThemeProvider';
import { mcAudio } from '../../utils/minecraftAudio';

interface MinecraftPanelProps {
  children: React.ReactNode;
  title?: string;
  subtitle?: string;
  pixelIcon?: PixelIconName;
  icon?: React.ReactNode;
  headerRight?: React.ReactNode;
  surface?: 'dark-stone' | 'cobblestone' | 'oak' | 'dirt' | 'mossy';
  headerStyle?: 'grass' | 'stone' | 'wood';
  className?: string;
  bodyClassName?: string;
}

export const GrassPanelHeader: React.FC<{
  title: string;
  subtitle?: string;
  pixelIcon?: PixelIconName;
  right?: React.ReactNode;
}> = ({ title, subtitle, pixelIcon, right }) => (
  <div className="mc-tex-grass-top border-b-4 border-[#141917] shadow-[inset_0_2px_0_#92E72C] px-3 py-2 flex items-center justify-between gap-2 select-none">
    <div className="flex items-center gap-2.5 min-w-0">
      {pixelIcon && (
        <div className="w-7 h-7 bg-[#252B29] border-2 border-[#141917] flex items-center justify-center flex-shrink-0">
          <PixelIcon name={pixelIcon} size={18} />
        </div>
      )}
      <div className="min-w-0">
        <h3 className="font-mc text-[15px] md:text-[16px] font-bold text-[#F5F5F5] mc-shadow truncate uppercase tracking-wide">
          {title}
        </h3>
        {subtitle && (
          <p className="font-mc text-[12px] text-[#E6F7D8] mc-shadow-sm truncate">{subtitle}</p>
        )}
      </div>
    </div>
    {right && <div className="flex items-center gap-2 flex-shrink-0">{right}</div>}
  </div>
);

export const MinecraftPanel: React.FC<MinecraftPanelProps> = ({
  children,
  title,
  subtitle,
  pixelIcon,
  icon,
  headerRight,
  surface = 'dark-stone',
  headerStyle = 'stone',
  className = '',
  bodyClassName = '',
}) => {
  const surfaceClass =
    surface === 'oak'
      ? 'mc-tex-oak mc-border-wood'
      : surface === 'cobblestone'
      ? 'mc-tex-cobblestone mc-border-stone'
      : surface === 'mossy'
      ? 'mc-tex-mossy mc-border-stone'
      : surface === 'dirt'
      ? 'mc-tex-dirt mc-border-wood'
      : 'mc-tex-dark-stone mc-border-stone';

  return (
    <div className={`font-mc rounded-none shadow-[0_6px_0_rgba(20,25,23,0.85)] flex flex-col ${surfaceClass} ${className}`}>
      {title &&
        (headerStyle === 'grass' ? (
          <GrassPanelHeader title={title} subtitle={subtitle} pixelIcon={pixelIcon} right={headerRight} />
        ) : (
          <div
            className={`px-3 py-2 border-b-2 border-[#141917] flex items-center justify-between gap-2 ${
              headerStyle === 'wood' ? 'bg-[#5c3c1e]/85' : 'bg-[#191d1c]/90'
            }`}
          >
            <div className="flex items-center gap-2 min-w-0">
              {pixelIcon ? <PixelIcon name={pixelIcon} size={18} /> : icon}
              <div className="min-w-0">
                <h3 className="text-[15px] font-bold text-[#F5F5F5] mc-shadow-sm truncate uppercase">
                  {title}
                </h3>
                {subtitle && <p className="text-[12px] text-[#C6C6C6] truncate">{subtitle}</p>}
              </div>
            </div>
            {headerRight && <div className="flex items-center gap-2 flex-shrink-0">{headerRight}</div>}
          </div>
        ))}
      <div className={`p-3 ${bodyClassName}`}>{children}</div>
    </div>
  );
};

export interface MinecraftTabItem {
  id: string;
  label: string;
  pixelIcon?: PixelIconName;
  badge?: string | number;
}

export const MinecraftTabs: React.FC<{
  tabs: MinecraftTabItem[];
  activeTab: string;
  onChange: (id: string) => void;
  className?: string;
}> = ({ tabs, activeTab, onChange, className = '' }) => (
  <div className={`flex flex-wrap gap-1.5 border-b-2 border-[#141917] pb-2 font-mc ${className}`}>
    {tabs.map((tab) => {
      const isActive = tab.id === activeTab;
      return (
        <button
          key={tab.id}
          type="button"
          onClick={() => {
            mcAudio.playClick();
            onChange(tab.id);
          }}
          className={`px-3 py-1.5 text-[13px] flex items-center gap-2 border-2 border-[#141917] transition-transform duration-100 active:translate-y-[1px] ${
            isActive
              ? 'mc-tex-grass-top text-[#F5F5F5] shadow-[inset_2px_2px_0px_#92E72C,inset_-2px_-2px_0px_#193516] mc-shadow-sm'
              : 'bg-[#3b4240] hover:bg-[#4c5452] text-[#C6C6C6] shadow-[inset_2px_2px_0px_#686868,inset_-2px_-2px_0px_#1f2422]'
          }`}
        >
          {tab.pixelIcon && <PixelIcon name={tab.pixelIcon} size={16} />}
          <span>{tab.label}</span>
          {tab.badge !== undefined && (
            <span className="px-1.5 py-0.2 text-[11px] bg-[#141917] text-[#92E72C] border border-[#328C08]">
              {tab.badge}
            </span>
          )}
        </button>
      );
    })}
  </div>
);

export const MinecraftTable: React.FC<{
  headers: string[];
  children: React.ReactNode;
  className?: string;
}> = ({ headers, children, className = '' }) => (
  <div className={`overflow-x-auto border-2 border-[#141917] bg-[#191d1c] font-mc ${className}`}>
    <table className="w-full text-left border-collapse">
      <thead>
        <tr className="bg-[#252B29] border-b-2 border-[#141917]">
          {headers.map((h, i) => (
            <th key={i} className="px-3 py-2 text-[13px] font-bold text-[#92E72C] uppercase mc-shadow-sm whitespace-nowrap">
              {h}
            </th>
          ))}
        </tr>
      </thead>
      <tbody className="divide-y divide-[#252B29] text-[13px] text-[#F5F5F5]">{children}</tbody>
    </table>
  </div>
);

export const MinecraftModal: React.FC<{
  open: boolean;
  onClose: () => void;
  title: string;
  pixelIcon?: PixelIconName;
  children: React.ReactNode;
  maxWidth?: string;
}> = ({ open, onClose, title, pixelIcon, children, maxWidth = 'max-w-lg' }) => {
  if (!open) return null;
  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/75 p-4 font-mc">
      <div className={`w-full ${maxWidth} mc-tex-dark-stone mc-border-stone shadow-[0_12px_32px_rgba(0,0,0,0.9)] mc-page-enter`}>
        <GrassPanelHeader
          title={title}
          pixelIcon={pixelIcon}
          right={
            <button
              type="button"
              onClick={() => {
                mcAudio.playClick();
                onClose();
              }}
              aria-label="Close modal"
              className="w-7 h-7 bg-[#D82C26] border-2 border-[#141917] shadow-[inset_1px_1px_0px_#ff807b] flex items-center justify-center hover:brightness-110 active:translate-y-[1px]"
            >
              <PixelIcon name="close" size={14} />
            </button>
          }
        />
        <div className="p-4 max-h-[80vh] overflow-y-auto">{children}</div>
      </div>
    </div>
  );
};

export const MinecraftTooltip: React.FC<{
  text: string;
  children: React.ReactNode;
}> = ({ text, children }) => {
  const [visible, setVisible] = useState(false);
  return (
    <div
      className="relative inline-flex"
      onMouseEnter={() => setVisible(true)}
      onMouseLeave={() => setVisible(false)}
    >
      {children}
      {visible && (
        <div className="pointer-events-none absolute bottom-full left-1/2 -translate-x-1/2 mb-1.5 z-50 whitespace-nowrap bg-[#141917] border-2 border-[#539C24] px-2.5 py-1 text-[12px] font-mc text-[#F5F5F5] shadow-lg">
          {text}
        </div>
      )}
    </div>
  );
};

export const MinecraftContextMenu: React.FC<{
  x: number;
  y: number;
  open: boolean;
  onClose: () => void;
  items: Array<{ label: string; pixelIcon?: PixelIconName; onClick: () => void; danger?: boolean }>;
}> = ({ x, y, open, onClose, items }) => {
  if (!open) return null;
  return (
    <>
      <div className="fixed inset-0 z-40" onClick={onClose} />
      <div
        style={{ left: x, top: y }}
        className="fixed z-50 min-w-[180px] mc-tex-dark-stone mc-border-stone p-1 font-mc shadow-2xl"
      >
        {items.map((it, idx) => (
          <button
            key={idx}
            type="button"
            onClick={() => {
              mcAudio.playClick();
              it.onClick();
              onClose();
            }}
            className={`w-full px-2.5 py-1.5 text-left text-[13px] flex items-center gap-2 hover:bg-[#328C08] ${
              it.danger ? 'text-[#ff7873]' : 'text-[#F5F5F5]'
            }`}
          >
            {it.pixelIcon && <PixelIcon name={it.pixelIcon} size={14} />}
            <span>{it.label}</span>
          </button>
        ))}
      </div>
    </>
  );
};

export const MinecraftToastContainer: React.FC = () => {
  const { toasts, dismissToast } = useMinecraftTheme();
  if (toasts.length === 0) return null;
  return (
    <div className="fixed top-16 right-4 z-50 flex flex-col gap-2 max-w-xs pointer-events-none font-mc">
      {toasts.map((t) => {
        const borderCol =
          t.variant === 'redstone'
            ? 'border-[#D82C26]'
            : t.variant === 'emerald'
            ? 'border-[#27C95B]'
            : 'border-[#EBC33F]';
        return (
          <div
            key={t.id}
            onClick={() => dismissToast(t.id)}
            className={`pointer-events-auto cursor-pointer bg-[#191d1c] border-2 ${borderCol} p-2.5 shadow-[0_6px_18px_rgba(0,0,0,0.85)] flex items-center gap-2.5 mc-page-enter`}
          >
            <div className="w-8 h-8 bg-[#252B29] border border-[#686868] flex items-center justify-center flex-shrink-0">
              <PixelIcon
                name={t.variant === 'redstone' ? 'warning' : t.variant === 'emerald' ? 'emerald' : 'grass'}
                size={18}
              />
            </div>
            <div className="min-w-0">
              <div className="text-[13px] font-bold text-[#EBC33F] truncate">{t.title}</div>
              {t.subtitle && <div className="text-[12px] text-[#F5F5F5] truncate">{t.subtitle}</div>}
            </div>
          </div>
        );
      })}
    </div>
  );
};

export const MinecraftProgressBar: React.FC<{
  value: number;
  max?: number;
  label?: string;
  color?: 'green' | 'cyan' | 'gold' | 'redstone';
}> = ({ value, max = 100, label, color = 'green' }) => {
  const pct = Math.max(0, Math.min(100, (value / max) * 100));
  const fillCol =
    color === 'cyan'
      ? 'bg-[#00CDE8]'
      : color === 'gold'
      ? 'bg-[#EBC33F]'
      : color === 'redstone'
      ? 'bg-[#D82C26]'
      : 'bg-[#539C24]';
  return (
    <div className="w-full font-mc">
      {label && (
        <div className="flex justify-between text-[12px] text-[#C6C6C6] mb-1">
          <span>{label}</span>
          <span>{Math.round(pct)}%</span>
        </div>
      )}
      <div className="h-3.5 bg-[#141917] border-2 border-[#686868] p-[1px]">
        <div className={`h-full ${fillCol} transition-all duration-200`} style={{ width: `${pct}%` }} />
      </div>
    </div>
  );
};

export const MinecraftLoadingScreen: React.FC<{ message?: string }> = ({
  message = 'Generating Terrain & Syncing CHASE...',
}) => (
  <div className="h-full w-full mc-tex-dirt flex flex-col items-center justify-center gap-4 p-6 font-mc">
    <PixelIcon name="grass" size={48} />
    <div className="text-[18px] font-bold text-[#F5F5F5] mc-shadow">{message}</div>
    <div className="w-64">
      <MinecraftProgressBar value={72} />
    </div>
  </div>
);

export const MinecraftScrollArea: React.FC<{
  children: React.ReactNode;
  className?: string;
}> = ({ children, className = '' }) => (
  <div className={`overflow-y-auto pr-1 ${className}`}>{children}</div>
);
