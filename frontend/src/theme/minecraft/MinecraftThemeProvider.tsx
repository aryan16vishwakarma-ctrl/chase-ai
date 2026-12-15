import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { mcAudio } from '../../utils/minecraftAudio';

export type GraphicsQuality = 'FAST' | 'FANCY' | 'HIGH';
export type EnvironmentBiome =
  | 'plains'
  | 'forest'
  | 'village'
  | 'jungle'
  | 'mountains'
  | 'sunset'
  | 'night'
  | 'cave'
  | 'snow';

export interface MinecraftToastItem {
  id: string;
  title: string;
  subtitle?: string;
  icon?: string;
  variant?: 'achievement' | 'emerald' | 'redstone' | 'info';
}

export interface MinecraftThemeSettings {
  graphicsQuality: GraphicsQuality;
  biome: EnvironmentBiome;
  uiAnimations: boolean;
  backgroundMovement: boolean;
  characterEffects: boolean;
  particles: boolean;
  uiSounds: boolean;
  footstepSounds: boolean;
  reducedMotion: boolean;
  targetFps: 30 | 60;
}

interface MinecraftThemeContextType {
  theme: MinecraftThemeSettings;
  updateTheme: (patch: Partial<MinecraftThemeSettings>) => void;
  toasts: MinecraftToastItem[];
  pushToast: (toast: Omit<MinecraftToastItem, 'id'>) => void;
  dismissToast: (id: string) => void;
}

const DEFAULT_THEME: MinecraftThemeSettings = {
  graphicsQuality: 'FANCY',
  biome: 'plains',
  uiAnimations: true,
  backgroundMovement: true,
  characterEffects: true,
  particles: true,
  uiSounds: true,
  footstepSounds: true,
  reducedMotion: false,
  targetFps: 60,
};

const STORAGE_KEY = 'chase_minecraft_theme_v1';

const MinecraftThemeContext = createContext<MinecraftThemeContextType | undefined>(undefined);

export const MinecraftThemeProvider: React.FC<{ children: ReactNode }> = ({ children }) => {
  const [theme, setTheme] = useState<MinecraftThemeSettings>(() => {
    try {
      const saved = localStorage.getItem(STORAGE_KEY);
      if (saved) return { ...DEFAULT_THEME, ...JSON.parse(saved) };
    } catch {}
    return DEFAULT_THEME;
  });

  const [toasts, setToasts] = useState<MinecraftToastItem[]>([]);

  useEffect(() => {
    mcAudio.enabled = theme.uiSounds;
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(theme));
    } catch {}
  }, [theme]);

  const updateTheme = (patch: Partial<MinecraftThemeSettings>) => {
    setTheme((prev) => ({ ...prev, ...patch }));
  };

  const pushToast = (toast: Omit<MinecraftToastItem, 'id'>) => {
    const id = `${Date.now()}-${Math.random().toString(36).slice(2, 6)}`;
    setToasts((prev) => [...prev.slice(-3), { ...toast, id }]);
    setTimeout(() => {
      setToasts((prev) => prev.filter((t) => t.id !== id));
    }, 4000);
  };

  const dismissToast = (id: string) => {
    setToasts((prev) => prev.filter((t) => t.id !== id));
  };

  return (
    <MinecraftThemeContext.Provider value={{ theme, updateTheme, toasts, pushToast, dismissToast }}>
      <div className={`font-mc text-[#F5F5F5] ${theme.reducedMotion || !theme.uiAnimations ? 'mc-reduced-motion' : ''}`}>
        {children}
      </div>
    </MinecraftThemeContext.Provider>
  );
};

export const useMinecraftTheme = () => {
  const ctx = useContext(MinecraftThemeContext);
  if (!ctx) throw new Error('useMinecraftTheme must be used inside MinecraftThemeProvider');
  return ctx;
};
