import React, { useState, useEffect, useRef } from 'react';
import { CharacterCanvas, MinecraftBiome } from '../character/CharacterCanvas';
import { generateSampleAnimationThumbnails } from '../character/AnimationThumbnailGenerator';
import { useApp } from '../store/AppContext';
import {
  DEFAULT_CHARACTER_CONFIG,
  MINECRAFT_SKIN_PRESETS,
} from '../character/CharacterConfig';
import { AssistantState } from '../types';
import { api } from '../services/api';
import { mcAudio } from '../utils/minecraftAudio';
import { useMinecraftTheme, GraphicsQuality } from '../theme/minecraft/MinecraftThemeProvider';
import { PixelIcon, PixelIconName } from './minecraft/PixelIcon';
import { MinecraftButton } from './minecraft/MinecraftButtons';
import { GrassPanelHeader } from './minecraft/MinecraftPanels';
import { PixelDropdown, PixelInput, PixelSlider, PixelToggle } from './minecraft/MinecraftForms';
import { McBadge } from './minecraft/McBadge';

type StudioSection =
  | 'home'
  | 'customize'
  | 'animations'
  | 'voice'
  | 'alarms'
  | 'apps'
  | 'skills'
  | 'appearance'
  | 'about';

interface SampleAnimDef {
  id: AssistantState;
  title: string;
  dialogue: string;
}

const SAMPLE_ANIMATIONS: SampleAnimDef[] = [
  { id: 'idle', title: 'Idle', dialogue: 'Standing by and ready for your commands.' },
  { id: 'walking', title: 'Walking', dialogue: 'Walking across the desktop with Minecraft stride.' },
  { id: 'running', title: 'Running', dialogue: 'Sprinting at full velocity.' },
  { id: 'jumping', title: 'Jumping', dialogue: 'Jumping with real gravity and landing.' },
  { id: 'sneaking', title: 'Sneaking', dialogue: 'Crouching in stealth sneak posture.' },
  { id: 'sitting', title: 'Sitting', dialogue: 'Seated at my desk with the voxel laptop.' },
  { id: 'thinking', title: 'Thinking', dialogue: 'Analyzing your request with local AI...' },
  { id: 'speaking', title: 'Talking', dialogue: 'Speaking responses aloud cleanly.' },
  { id: 'listening', title: 'Listening', dialogue: 'Listening attentively for your voice.' },
  { id: 'happy', title: 'Happy', dialogue: 'Task completed successfully!' },
  { id: 'sleeping', title: 'Sleeping', dialogue: 'Resting in power-saving mode.' },
  { id: 'waking', title: 'Waking Up', dialogue: 'Good morning! Ready to start the day.' },
  { id: 'interacting', title: 'Interacting', dialogue: 'Launching apps and managing workspace tools.' },
];

export const MinecraftDashboard: React.FC<{ initialSection?: StudioSection }> = ({
  initialSection = 'home',
}) => {
  const {
    characterConfig,
    setCharacterConfig,
    characterState,
    setCharacterState,
    setActivePage,
    setConnectedAppsTab,
    setCurrentSpeechText,
    isVoiceListening,
    startVoiceCommand,
    stopVoiceCommand,
    isWakeWordActive,
    toggleWakeWord,
    aiStatus,
    telemetry,
    isCompanionEnabled,
    toggleDesktopCompanion,
  } = useApp();

  const { theme, updateTheme, pushToast } = useMinecraftTheme();

  const [activeSection, setActiveSection] = useState<StudioSection>(initialSection);
  const [rotationAngle, setRotationAngle] = useState<number>(0.2);
  const [zoomLevel, setZoomLevel] = useState<number>(0.7);
  const [syncStatus, setSyncStatus] = useState<'synced' | 'syncing' | 'error'>('synced');
  const [thumbnails, setThumbnails] = useState<Record<string, string>>({});
  const [hoverAnim, setHoverAnim] = useState<AssistantState | null>(null);
  const [alarmTime, setAlarmTime] = useState<string>('06:30');
  const [roamingEnabled, setRoamingEnabled] = useState<boolean>(true);
  const [companionSize, setCompanionSize] = useState<number>(145);
  const [walkSpeed, setWalkSpeed] = useState<number>(2.4);
  const [clickThrough, setClickThrough] = useState<boolean>(false);
  const [recentLogs, setRecentLogs] = useState<any[]>([]);
  const skinInputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    setActiveSection(initialSection);
  }, [initialSection]);

  // Load real recent activity logs
  useEffect(() => {
    api.getActivityLogs().then((logs) => setRecentLogs((logs || []).slice(0, 4))).catch(() => {});
  }, []);

  // Generate real 3D rig thumbnails for all 13 sample animation cards
  useEffect(() => {
    let active = true;
    generateSampleAnimationThumbnails(
      characterConfig,
      SAMPLE_ANIMATIONS.map((a) => a.id)
    )
      .then((map) => {
        if (active) setThumbnails(map);
      })
      .catch(console.warn);
    return () => {
      active = false;
    };
  }, [
    characterConfig.customSkinTexture,
    characterConfig.modelType,
    characterConfig.body?.skinTone,
    characterConfig.hair?.color,
    characterConfig.face?.eyeColor,
    characterConfig.clothing?.primaryColor,
    characterConfig.clothing?.secondaryColor,
    characterConfig.clothing?.bootColor,
    characterConfig.accessories?.headphones,
    characterConfig.accessories?.headphonesColor,
  ]);

  // Auto-sync customization changes to backend & Electron companion
  useEffect(() => {
    setSyncStatus('syncing');
    const timer = setTimeout(() => {
      api
        .applyCharacterToDesktop(characterConfig)
        .then(() => setSyncStatus('synced'))
        .catch(() => setSyncStatus('error'));
    }, 450);
    return () => clearTimeout(timer);
  }, [characterConfig]);

  const handleApplyToDesktop = async () => {
    mcAudio.playLevelUp();
    setSyncStatus('syncing');
    try {
      await api.applyCharacterToDesktop(characterConfig);
      window.electronAPI?.syncCompanion({
        config: characterConfig,
        state: characterState,
        speech: 'Appearance & pose synchronized!',
      });
      setSyncStatus('synced');
      pushToast({
        title: 'Desktop Companion Updated',
        subtitle: 'Applied current CHASE skin and pose.',
        variant: 'emerald',
      });
    } catch {
      setSyncStatus('error');
    }
  };

  const handleSelectAnimation = (anim: SampleAnimDef) => {
    setCharacterState(anim.id);
    setCurrentSpeechText(anim.dialogue);
    if (anim.id === 'happy') mcAudio.playLevelUp();
    else if (anim.id === 'waking') mcAudio.playAlarm();
    else mcAudio.playPop();
  };

  const handleApplyPreset = (preset: (typeof MINECRAFT_SKIN_PRESETS)[0]) => {
    setCharacterConfig((prev) => ({
      ...prev,
      customSkinTexture: undefined,
      skinPreset: preset.id,
      body: { ...prev.body, ...(preset.config.body || {}) },
      hair: { ...prev.hair, ...(preset.config.hair || {}) },
      face: { ...prev.face, ...(preset.config.face || {}) },
      clothing: { ...prev.clothing, ...(preset.config.clothing || {}) },
      accessories: { ...prev.accessories, ...(preset.config.accessories || {}) },
      effects: { ...prev.effects, ...(preset.config.effects || {}) },
    }));
    mcAudio.playLevelUp();
    pushToast({ title: 'Skin Equipped', subtitle: preset.name, variant: 'achievement' });
  };

  const handleImportSkinPng = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      if (typeof reader.result === 'string') {
        setCharacterConfig((prev) => ({
          ...prev,
          customSkinTexture: reader.result as string,
          skinPreset: 'custom_png',
        }));
        mcAudio.playLevelUp();
        pushToast({ title: 'Custom 64x64 Skin Loaded', subtitle: file.name, variant: 'emerald' });
      }
    };
    reader.readAsDataURL(file);
  };

  const studioNavItems: Array<{ id: StudioSection; label: string; pixelIcon: PixelIconName }> = [
    { id: 'home', label: 'Overview', pixelIcon: 'grass' },
    { id: 'customize', label: 'Customize', pixelIcon: 'chestplate' },
    { id: 'animations', label: 'Animations', pixelIcon: 'pose' },
    { id: 'voice', label: 'Voice & AI', pixelIcon: 'mic' },
    { id: 'alarms', label: 'Alarms & Routine', pixelIcon: 'clock' },
    { id: 'apps', label: 'Connected Apps', pixelIcon: 'redstone-link' },
    { id: 'skills', label: 'Skills & Tools', pixelIcon: 'computer' },
    { id: 'appearance', label: 'Appearance', pixelIcon: 'diamond' },
    { id: 'about', label: 'About CHASE', pixelIcon: 'written-book' },
  ];

  const previewState = hoverAnim || characterState;

  return (
    <div className="h-full w-full overflow-y-auto mc-stone-bg p-3 lg:p-4 flex flex-col gap-3.5 font-mc select-none">
      {/* =====================================================================
          1. MAIN CHARACTER STUDIO & COMPANION PANEL (THREE-COLUMN COMPOSITION)
         ===================================================================== */}
      <div className="mc-tex-dark-stone mc-border-stone shadow-[0_8px_0_rgba(20,25,23,0.9)] flex flex-col">
        <GrassPanelHeader
          title="CHASE — CHARACTER STUDIO & COMPANION HUB"
          subtitle="Live 3D Minecraft Rig, Real Desktop Sync & Assistant Controls"
          pixelIcon="player"
          right={
            <div className="flex items-center gap-2">
              <McBadge variant={isCompanionEnabled ? 'emerald' : 'stone'}>
                {isCompanionEnabled ? 'COMPANION ON' : 'COMPANION OFF'}
              </McBadge>
              <MinecraftButton
                variant={isCompanionEnabled ? 'redstone' : 'grass'}
                size="xs"
                onClick={toggleDesktopCompanion}
              >
                {isCompanionEnabled ? 'HIDE PET' : 'SPAWN PET'}
              </MinecraftButton>
            </div>
          }
        />

        <div className="grid grid-cols-1 lg:grid-cols-12">
          {/* LEFT COLUMN: Compact Stone-Textured Studio Navigation */}
          <div className="lg:col-span-3 border-b-2 lg:border-b-0 lg:border-r-4 border-[#141917] bg-[#191d1c] p-2.5 flex flex-col gap-1.5">
            {studioNavItems.map((btn) => (
              <MinecraftButton
                key={btn.id}
                variant="stone"
                active={activeSection === btn.id}
                pixelIcon={btn.pixelIcon}
                size="sm"
                onClick={() => setActiveSection(btn.id)}
                className="w-full justify-start text-left"
              >
                <span className="truncate">{btn.label}</span>
              </MinecraftButton>
            ))}

            {/* Quick System Snapshot */}
            <div className="mt-auto pt-2 border-t-2 border-[#252B29] text-[12px] text-[#C6C6C6] space-y-1">
              <div className="flex justify-between">
                <span>Graphics:</span>
                <span className="text-[#92E72C] font-bold">{theme.graphicsQuality}</span>
              </div>
              {telemetry && (
                <div className="flex justify-between">
                  <span>System:</span>
                  <span className="text-[#00CDE8]">{Math.round(telemetry.cpu_usage)}% CPU</span>
                </div>
              )}
            </div>
          </div>

          {/* CENTER COLUMN: Detailed Voxel Scene & Bounded 3D Player Model */}
          <div className="lg:col-span-4 border-b-2 lg:border-b-0 lg:border-r-4 border-[#141917] bg-[#141917] relative flex flex-col min-h-[370px] lg:min-h-[430px]">
            {/* Top Environment & Camera Controls Bar */}
            <div className="p-2 bg-[#191d1c] border-b-2 border-[#141917] flex items-center justify-between gap-2 flex-wrap">
              <div className="flex items-center gap-1.5">
                <PixelIcon name="grass" size={16} />
                <span className="text-[12px] text-[#92E72C] uppercase font-bold">
                  {theme.biome}
                </span>
              </div>
              <div className="flex items-center gap-1">
                <MinecraftButton size="xs" variant="stone" onClick={() => setRotationAngle(0)}>
                  FRONT
                </MinecraftButton>
                <MinecraftButton size="xs" variant="stone" onClick={() => setRotationAngle(Math.PI / 2)}>
                  SIDE
                </MinecraftButton>
                <MinecraftButton size="xs" variant="stone" onClick={() => setRotationAngle(Math.PI)}>
                  BACK
                </MinecraftButton>
              </div>
            </div>

            {/* 3D Canvas Viewport */}
            <div className="relative flex-1 min-h-[310px]">
              <button
                type="button"
                onClick={() => {
                  mcAudio.playClick();
                  setRotationAngle((p) => p - Math.PI / 4);
                }}
                aria-label="Rotate Left"
                className="absolute left-2 top-1/2 -translate-y-1/2 z-10 w-8 h-8 mc-tex-stone-brick mc-border-stone-btn flex items-center justify-center"
              >
                <PixelIcon name="arrow-left" size={16} />
              </button>

              <button
                type="button"
                onClick={() => {
                  mcAudio.playClick();
                  setRotationAngle((p) => p + Math.PI / 4);
                }}
                aria-label="Rotate Right"
                className="absolute right-2 top-1/2 -translate-y-1/2 z-10 w-8 h-8 mc-tex-stone-brick mc-border-stone-btn flex items-center justify-center"
              >
                <PixelIcon name="arrow-right" size={16} />
              </button>

              <CharacterCanvas
                config={characterConfig}
                state={previewState}
                rotationAngle={rotationAngle}
                zoomLevel={zoomLevel}
                showPedestal={true}
                biome={theme.biome as MinecraftBiome}
                className="w-full h-full"
              />

              {/* Bottom Overlay State & Zoom */}
              <div className="absolute bottom-2 left-2 right-2 flex items-center justify-between pointer-events-none">
                <span className="px-2.5 py-1 bg-[#141917]/90 border-2 border-[#539C24] text-[12px] text-[#92E72C] font-bold uppercase">
                  STATE: {previewState}
                </span>
                <div className="flex items-center gap-1 pointer-events-auto">
                  <MinecraftButton
                    size="xs"
                    variant="stone"
                    onClick={() => setZoomLevel((z) => Math.max(0.48, +(z - 0.08).toFixed(2)))}
                  >
                    -
                  </MinecraftButton>
                  <MinecraftButton
                    size="xs"
                    variant="stone"
                    onClick={() => setZoomLevel((z) => Math.min(0.95, +(z + 0.08).toFixed(2)))}
                  >
                    +
                  </MinecraftButton>
                </div>
              </div>
            </div>
          </div>

          {/* RIGHT COLUMN: Desktop Companion Controls & Active Studio Sub-Panel */}
          <div className="lg:col-span-5 p-3.5 flex flex-col justify-between gap-3 bg-[#252B29]">
            {/* Sub-header */}
            <div className="flex items-center justify-between pb-2 border-b-2 border-[#141917]">
              <div className="flex items-center gap-2.5">
                <PixelIcon name="creeper" size={22} />
                <div>
                  <h3 className="text-[16px] font-bold text-[#F5F5F5] mc-shadow-sm">
                    Your Assistant: CHASE
                  </h3>
                  <p className="text-[12px] text-[#00CDE8]">
                    Minecraft Voxel Desktop Companion
                  </p>
                </div>
              </div>
              <McBadge variant={aiStatus?.status === 'online' ? 'emerald' : 'gold'}>
                {aiStatus?.status === 'online' ? 'OLLAMA READY' : 'LOCAL AI'}
              </McBadge>
            </div>

            {/* DYNAMIC STUDIO SECTION CONTENT */}
            <div className="flex-1 overflow-y-auto max-h-[300px] pr-1">
              {activeSection === 'home' && (
                <div className="space-y-3">
                  {/* 2x3 Quick-Action Grid matching reference */}
                  <div className="grid grid-cols-2 gap-2.5">
                    {[
                      { section: 'customize' as StudioSection, label: 'Character Customization', icon: 'chestplate' as PixelIconName, accent: 'bg-[#0099B0]' },
                      { section: 'animations' as StudioSection, label: 'Animation Settings', icon: 'pose' as PixelIconName, accent: 'bg-[#539C24]' },
                      { section: 'voice' as StudioSection, label: 'Voice & Personality', icon: 'mic' as PixelIconName, accent: 'bg-[#00CDE8]/80' },
                      { section: 'alarms' as StudioSection, label: 'Alarms & Wake-up', icon: 'clock' as PixelIconName, accent: 'bg-[#EBC33F]' },
                      { section: 'apps' as StudioSection, label: 'Connected Accounts', icon: 'redstone-link' as PixelIconName, accent: 'bg-[#27C95B]' },
                      { section: 'skills' as StudioSection, label: 'Skills & Tools', icon: 'computer' as PixelIconName, accent: 'bg-[#B18A50]' },
                    ].map((qa) => (
                      <button
                        key={qa.section}
                        type="button"
                        onClick={() => {
                          mcAudio.playClick();
                          setActiveSection(qa.section);
                        }}
                        className="mc-tex-stone-brick mc-border-stone-btn p-2.5 flex flex-col items-center justify-center gap-2 text-center"
                      >
                        <div className={`w-10 h-10 ${qa.accent} border-2 border-[#141917] flex items-center justify-center shadow-[inset_1px_1px_0_rgba(255,255,255,0.4)]`}>
                          <PixelIcon name={qa.icon} size={22} />
                        </div>
                        <span className="text-[12px] font-bold text-[#F5F5F5] mc-shadow-sm leading-tight">
                          {qa.label}
                        </span>
                      </button>
                    ))}
                  </div>

                  {/* Actual Recent Activity Feed */}
                  {recentLogs.length > 0 && (
                    <div className="bg-[#141917] border-2 border-[#686868] p-2 space-y-1">
                      <div className="text-[11px] text-[#92E72C] font-bold uppercase">
                        Recent Assistant Actions
                      </div>
                      {recentLogs.slice(0, 2).map((l, i) => (
                        <div key={i} className="text-[11px] text-[#C6C6C6] truncate flex justify-between gap-2">
                          <span className="truncate">{l.description}</span>
                          <span className="text-[#00CDE8] shrink-0">{l.status}</span>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              )}

              {activeSection === 'customize' && (
                <div className="space-y-3 text-[13px]">
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-[#92E72C] font-bold">Skin Inventory:</span>
                    <div className="flex gap-1.5">
                      <input
                        ref={skinInputRef}
                        type="file"
                        accept="image/png"
                        onChange={handleImportSkinPng}
                        className="hidden"
                      />
                      <MinecraftButton
                        size="xs"
                        variant="diamond"
                        onClick={() => skinInputRef.current?.click()}
                      >
                        Import 64x64 PNG
                      </MinecraftButton>
                      <MinecraftButton
                        size="xs"
                        variant="stone"
                        onClick={() => {
                          setCharacterConfig(DEFAULT_CHARACTER_CONFIG);
                          mcAudio.playPop();
                        }}
                      >
                        Reset
                      </MinecraftButton>
                    </div>
                  </div>

                  <div className="grid grid-cols-2 gap-1.5">
                    {MINECRAFT_SKIN_PRESETS.slice(0, 6).map((p) => (
                      <button
                        key={p.id}
                        type="button"
                        onClick={() => handleApplyPreset(p)}
                        className={`p-2 text-left border-2 border-[#141917] transition ${
                          characterConfig.skinPreset === p.id
                            ? 'mc-tex-grass-top text-[#F5F5F5] shadow-[inset_1px_1px_0_#92E72C]'
                            : 'bg-[#191d1c] hover:bg-[#313836] text-[#C6C6C6]'
                        }`}
                      >
                        <div className="text-[12px] font-bold truncate">{p.name}</div>
                      </button>
                    ))}
                  </div>

                  {/* Equipment, Proportions & Colours */}
                  <div className="grid grid-cols-2 gap-2.5 bg-[#191d1c] p-2.5 border-2 border-[#141917]">
                    <label className="flex items-center justify-between gap-2">
                      <span className="text-[12px]">Hoodie:</span>
                      <input
                        type="color"
                        value={characterConfig.clothing?.primaryColor || '#191d1c'}
                        onChange={(e) =>
                          setCharacterConfig((prev) => ({
                            ...prev,
                            customSkinTexture: undefined,
                            clothing: { ...prev.clothing, primaryColor: e.target.value },
                          }))
                        }
                        className="w-8 h-6 bg-transparent border border-[#686868] cursor-pointer"
                      />
                    </label>
                    <label className="flex items-center justify-between gap-2">
                      <span className="text-[12px]">Accent 'C':</span>
                      <input
                        type="color"
                        value={characterConfig.clothing?.secondaryColor || '#00CDE8'}
                        onChange={(e) =>
                          setCharacterConfig((prev) => ({
                            ...prev,
                            customSkinTexture: undefined,
                            clothing: { ...prev.clothing, secondaryColor: e.target.value },
                          }))
                        }
                        className="w-8 h-6 bg-transparent border border-[#686868] cursor-pointer"
                      />
                    </label>
                    <label className="flex items-center justify-between gap-2">
                      <span className="text-[12px]">Hair:</span>
                      <input
                        type="color"
                        value={characterConfig.hair?.color || '#4a2b18'}
                        onChange={(e) =>
                          setCharacterConfig((prev) => ({
                            ...prev,
                            customSkinTexture: undefined,
                            hair: { ...prev.hair, color: e.target.value },
                          }))
                        }
                        className="w-8 h-6 bg-transparent border border-[#686868] cursor-pointer"
                      />
                    </label>
                    <label className="flex items-center justify-between gap-2">
                      <span className="text-[12px]">Eyes:</span>
                      <input
                        type="color"
                        value={characterConfig.face?.eyeColor || '#00CDE8'}
                        onChange={(e) =>
                          setCharacterConfig((prev) => ({
                            ...prev,
                            customSkinTexture: undefined,
                            face: { ...prev.face, eyeColor: e.target.value },
                          }))
                        }
                        className="w-8 h-6 bg-transparent border border-[#686868] cursor-pointer"
                      />
                    </label>
                  </div>

                  <div className="flex items-center justify-between bg-[#191d1c] p-2 border-2 border-[#141917]">
                    <span className="text-[12px]">Arm Model:</span>
                    <div className="flex gap-1.5">
                      <MinecraftButton
                        size="xs"
                        active={(characterConfig.modelType || 'default') === 'default'}
                        onClick={() => setCharacterConfig((p) => ({ ...p, modelType: 'default' }))}
                      >
                        Classic (4px)
                      </MinecraftButton>
                      <MinecraftButton
                        size="xs"
                        active={characterConfig.modelType === 'slim'}
                        onClick={() => setCharacterConfig((p) => ({ ...p, modelType: 'slim' }))}
                      >
                        Slim (3px)
                      </MinecraftButton>
                    </div>
                  </div>

                  <div className="flex items-center justify-between bg-[#191d1c] p-2 border-2 border-[#141917]">
                    <span className="text-[12px]">Cyan Block Headset:</span>
                    <PixelToggle
                      enabled={characterConfig.accessories?.headphones !== false}
                      onToggle={(v) =>
                        setCharacterConfig((p) => ({
                          ...p,
                          accessories: { ...p.accessories, headphones: v },
                        }))
                      }
                    />
                  </div>
                </div>
              )}

              {activeSection === 'animations' && (
                <div className="space-y-3 text-[13px]">
                  <div className="flex items-center justify-between bg-[#191d1c] p-2.5 border-2 border-[#141917]">
                    <span>Desktop Roaming:</span>
                    <PixelToggle
                      enabled={roamingEnabled}
                      onToggle={(val) => {
                        setRoamingEnabled(val);
                        window.electronAPI?.setCompanionBehavior({ roaming: val });
                        setCharacterState(val ? 'walking' : 'idle');
                      }}
                    />
                  </div>

                  <PixelSlider
                    label="Desktop Companion Height"
                    min={110}
                    max={220}
                    step={5}
                    value={companionSize}
                    displayValue={`${companionSize}px`}
                    onChange={(v) => {
                      setCompanionSize(v);
                      window.electronAPI?.setCompanionBehavior({ size: v });
                    }}
                  />

                  <PixelSlider
                    label="Walking Speed"
                    min={1}
                    max={5}
                    step={0.2}
                    value={walkSpeed}
                    displayValue={`${walkSpeed.toFixed(1)}x`}
                    onChange={(v) => {
                      setWalkSpeed(v);
                      window.electronAPI?.setCompanionBehavior({ speed: v });
                    }}
                  />

                  <div className="flex items-center justify-between bg-[#191d1c] p-2.5 border-2 border-[#141917]">
                    <span>Click-Through Overlay:</span>
                    <PixelToggle
                      enabled={clickThrough}
                      onToggle={(v) => {
                        setClickThrough(v);
                        window.electronAPI?.setCompanionBehavior({ clickThrough: v });
                      }}
                    />
                  </div>
                </div>
              )}

              {activeSection === 'voice' && (
                <div className="space-y-3 text-[13px]">
                  <div className="flex items-center justify-between bg-[#191d1c] p-3 border-2 border-[#141917]">
                    <div>
                      <div className="font-bold">Wake Word ("Hey CHASE")</div>
                      <div className="text-[11px] text-[#C6C6C6]">Hands-free background trigger</div>
                    </div>
                    <PixelToggle enabled={isWakeWordActive} onToggle={toggleWakeWord} />
                  </div>

                  <MinecraftButton
                    variant={isVoiceListening ? 'redstone' : 'diamond'}
                    pixelIcon="mic"
                    onClick={isVoiceListening ? stopVoiceCommand : startVoiceCommand}
                    className="w-full"
                  >
                    {isVoiceListening ? 'Stop Listening' : 'Start Voice Command (Alt+V)'}
                  </MinecraftButton>

                  <MinecraftButton
                    variant="grass"
                    pixelIcon="speech"
                    onClick={() => setActivePage('talk')}
                    className="w-full"
                  >
                    Open Talk to CHASE Dialogue
                  </MinecraftButton>
                </div>
              )}

              {activeSection === 'alarms' && (
                <div className="space-y-3 text-[13px]">
                  <PixelInput
                    label="Morning Alarm Time"
                    type="time"
                    value={alarmTime}
                    onChange={(e) => setAlarmTime(e.target.value)}
                  />
                  <MinecraftButton
                    variant="grass"
                    pixelIcon="clock"
                    onClick={() => {
                      mcAudio.playAlarm();
                      setCharacterState('waking');
                      setCurrentSpeechText(`Alarm triggered for ${alarmTime}! Good morning!`);
                      pushToast({ title: 'Alarm Activated', subtitle: `Wake-up routine set for ${alarmTime}`, variant: 'achievement' });
                    }}
                    className="w-full"
                  >
                    Test Wake-Up Routine
                  </MinecraftButton>
                </div>
              )}

              {activeSection === 'apps' && (
                <div className="space-y-2.5 text-[13px]">
                  <div className="grid grid-cols-2 gap-2">
                    {[
                      { id: 'gmail' as const, label: 'Gmail', icon: 'envelope' as PixelIconName },
                      { id: 'spotify' as const, label: 'Spotify', icon: 'disc' as PixelIconName },
                      { id: 'calendar' as const, label: 'Calendar', icon: 'calendar' as PixelIconName },
                      { id: 'drive' as const, label: 'Drive', icon: 'drive' as PixelIconName },
                    ].map((svc) => (
                      <MinecraftButton
                        key={svc.id}
                        variant="stone"
                        pixelIcon={svc.icon}
                        onClick={() => {
                          setConnectedAppsTab(svc.id);
                          setActivePage('connected-apps');
                        }}
                      >
                        {svc.label}
                      </MinecraftButton>
                    ))}
                  </div>
                  <MinecraftButton
                    variant="grass"
                    pixelIcon="redstone-link"
                    onClick={() => setActivePage('connected-apps')}
                    className="w-full"
                  >
                    Manage All Connections
                  </MinecraftButton>
                </div>
              )}

              {activeSection === 'skills' && (
                <div className="grid grid-cols-2 gap-2 text-[13px]">
                  <MinecraftButton variant="stone" pixelIcon="paper-emerald" onClick={() => setActivePage('invoices')}>
                    Invoices
                  </MinecraftButton>
                  <MinecraftButton variant="stone" pixelIcon="chest" onClick={() => setActivePage('files')}>
                    File Chest
                  </MinecraftButton>
                  <MinecraftButton variant="stone" pixelIcon="computer" onClick={() => setActivePage('computer')}>
                    PC Control
                  </MinecraftButton>
                  <MinecraftButton variant="stone" pixelIcon="bookshelf" onClick={() => setActivePage('documents')}>
                    Documents
                  </MinecraftButton>
                  <MinecraftButton variant="stone" pixelIcon="repeater" onClick={() => setActivePage('automation')}>
                    Automation
                  </MinecraftButton>
                  <MinecraftButton variant="stone" pixelIcon="enchanted-book" onClick={() => setActivePage('memory')}>
                    Memory
                  </MinecraftButton>
                </div>
              )}

              {activeSection === 'appearance' && (
                <div className="space-y-2.5 text-[13px]">
                  <PixelDropdown
                    label="Voxel Scene Environment"
                    value={theme.biome}
                    onChange={(e) => updateTheme({ biome: e.target.value as any })}
                  >
                    <option value="plains">Plains Grassland (Default)</option>
                    <option value="forest">Oak Forest</option>
                    <option value="village">Minecraft Village</option>
                    <option value="jungle">Lush Jungle</option>
                    <option value="mountains">Stone Mountains</option>
                    <option value="sunset">Sunset Horizon</option>
                    <option value="night">Starry Night</option>
                    <option value="cave">Lantern Cave</option>
                    <option value="snow">Snowy Tundra</option>
                  </PixelDropdown>

                  <PixelDropdown
                    label="Graphics Quality"
                    value={theme.graphicsQuality}
                    onChange={(e) => updateTheme({ graphicsQuality: e.target.value as GraphicsQuality })}
                  >
                    <option value="FAST">FAST (Static / Battery Saver)</option>
                    <option value="FANCY">FANCY (Balanced 60 FPS)</option>
                    <option value="HIGH">HIGH (Enhanced Lighting)</option>
                  </PixelDropdown>

                  <div className="flex items-center justify-between bg-[#191d1c] p-2 border-2 border-[#141917]">
                    <span>UI Click Sounds:</span>
                    <PixelToggle enabled={theme.uiSounds} onToggle={(v) => updateTheme({ uiSounds: v })} />
                  </div>
                </div>
              )}

              {activeSection === 'about' && (
                <div className="space-y-2 bg-[#191d1c] p-3 border-2 border-[#141917] text-[13px]">
                  <div className="font-bold text-[#92E72C]">CHASE Desktop AI Companion v2.0</div>
                  <p className="text-[#C6C6C6] leading-relaxed">
                    Minecraft-themed desktop assistant featuring a real skinview3d articulated player rig, local Ollama AI, voice commands, ReportLab PDF invoicing, and connected accounts.
                  </p>
                </div>
              )}
            </div>

            {/* Bottom Desktop Synchronization Status & Apply Button */}
            <div className="pt-2.5 border-t-2 border-[#141917] flex items-center justify-between gap-2 flex-wrap">
              <div className="flex items-center gap-1.5 text-[12px]">
                <PixelIcon name={syncStatus === 'error' ? 'warning' : 'check'} size={14} />
                <span className={syncStatus === 'error' ? 'text-[#ff7873]' : 'text-[#92E72C]'}>
                  {syncStatus === 'syncing'
                    ? 'Syncing...'
                    : syncStatus === 'error'
                    ? 'Backend Offline'
                    : 'Synced with Desktop'}
                </span>
              </div>
              <MinecraftButton
                variant="grass"
                size="sm"
                pixelIcon="save"
                onClick={handleApplyToDesktop}
              >
                Apply to Desktop Companion
              </MinecraftButton>
            </div>
          </div>
        </div>
      </div>

      {/* =====================================================================
          2. FULL-WIDTH SAMPLE ANIMATIONS PANEL (13 REAL RIG THUMBNAIL CARDS)
         ===================================================================== */}
      <div className="mc-tex-dark-stone mc-border-stone shadow-[0_6px_0_rgba(20,25,23,0.85)] flex flex-col">
        <GrassPanelHeader
          title="CHASE — SAMPLE ANIMATIONS"
          subtitle="Select any pose to animate CHASE in real-time (13 poses rendered from live character rig)"
          pixelIcon="pose"
          right={<McBadge variant="cyan">ACTIVE: {characterState.toUpperCase()}</McBadge>}
        />

        <div className="p-3 overflow-x-auto">
          <div className="flex gap-2.5 min-w-max pb-1">
            {SAMPLE_ANIMATIONS.map((anim) => {
              const isSelected = characterState === anim.id;
              const thumbUrl = thumbnails[anim.id];
              return (
                <button
                  key={anim.id}
                  type="button"
                  onMouseEnter={() => setHoverAnim(anim.id)}
                  onMouseLeave={() => setHoverAnim(null)}
                  onClick={() => handleSelectAnimation(anim)}
                  className={`w-[104px] shrink-0 p-2 border-2 border-[#141917] flex flex-col items-center gap-1.5 transition-transform duration-100 active:translate-y-[2px] ${
                    isSelected
                      ? 'mc-tex-grass-top shadow-[inset_2px_2px_0px_#92E72C,inset_-2px_-2px_0px_#193516]'
                      : 'bg-[#191d1c] hover:bg-[#2a312e] shadow-[inset_2px_2px_0px_#48504d,inset_-2px_-2px_0px_#0d100f]'
                  }`}
                >
                  <div className="w-20 h-20 mc-tex-inventory-slot border-2 border-[#141917] flex items-center justify-center overflow-hidden">
                    {thumbUrl ? (
                      <img
                        src={thumbUrl}
                        alt={`${anim.title} pose`}
                        className="w-full h-full object-contain mc-pixelated"
                      />
                    ) : (
                      <PixelIcon name="pose" size={28} />
                    )}
                  </div>
                  <span className="text-[12px] font-bold text-[#F5F5F5] mc-shadow-sm truncate w-full text-center">
                    {anim.title}
                  </span>
                </button>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
};
