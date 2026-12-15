export interface ElectronAPI {
  isElectron: boolean;
  minimizeWindow: () => void;
  maximizeWindow: () => void;
  closeWindow: () => void;
  toggleCompanion: (enabled?: boolean) => Promise<boolean>;
  getCompanionState: () => Promise<{ enabled: boolean; x: number; y: number; size: number }>;
  syncCompanion: (payload: { config?: any; state?: string; speech?: string }) => void;
  setCompanionBehavior: (payload: {
    roaming?: boolean;
    speed?: number;
    runSpeed?: number;
    size?: number;
    dock?: string;
    followCursor?: boolean;
    clickThrough?: boolean;
  }) => void;
  moveCompanionBy: (dx: number, dy: number) => void;
  onCompanionSync: (callback: (payload: { config?: any; state?: string; speech?: string; direction?: number; moveState?: string }) => void) => () => void;
}

declare global {
  interface Window {
    electronAPI?: ElectronAPI;
  }
}
