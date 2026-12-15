import { CharacterConfig, TransformationForm } from '../types';

export const DEFAULT_CHARACTER_CONFIG: CharacterConfig = {
  characterType: 'voxel',
  modelType: 'default',
  skinPreset: 'chase_default',
  biome: 'plains',
  animationSpeed: 'normal',
  desktopSize: 'medium',
  desktopPosition: 'free',
  opacity: 1.0,
  soundEffects: true,
  transformation: 'base',
  body: {
    height: 1.0,
    headSize: 1.0,
    bodyWidth: 1.0,
    armLength: 1.0,
    legLength: 1.0,
    skinTone: '#ffcd94',
    bodyTexture: 'athletic',
    muscleDefinition: 1.0,
    shoulderWidth: 1.0,
    armSize: 1.0,
    legSize: 1.0,
  },
  face: {
    eyeShape: 'pixel',
    eyeSize: 1.0,
    eyeColor: '#00CFFF',
    eyeGlow: true,
    eyeSpacing: 1.0,
    eyebrows: 'sharp',
    mouthShape: 'confident',
    expression: 'confident',
  },
  hair: {
    style: 'classic_spiky',
    color: '#3d2314', // Rich brown pixel hair
    length: 1.0,
    accessory: 'none',
    glow: false,
    metallic: false,
    auraIntensity: 0.0,
  },
  clothing: {
    outfit: 'hoodie',
    primaryColor: '#18181b', // Signature Black Hoodie
    secondaryColor: '#00CFFF', // Diamond Cyan Hoodie accents & 'G' logo
    wristbandColor: '#00CFFF',
    sashColor: '#00CFFF',
    bootColor: '#00CFFF', // Cyan and white sneakers
    armor: 'none',
    material: 'cloth',
  },
  accessories: {
    glasses: 'none',
    headwear: 'none',
    headphones: true, // Signature Cyan Headset
    headphonesColor: '#00CFFF',
    backpack: false,
    watch: false,
    scarf: false,
  },
  effects: {
    aura: 'none',
    auraColor: '#00CFFF',
    particles: 'none',
    outlineColor: '#000000',
    glowIntensity: 0.0,
    lightning: false,
    energyRings: false,
    groundShockwaves: false,
  },
};

export const MINECRAFT_SKIN_PRESETS = [
  {
    id: 'chase_default',
    name: 'CHASE (Default Companion)',
    desc: 'Black hoodie with diamond-cyan details, "C" emblem, cyan headset, brown pixel hair & blue eyes',
    config: {
      body: { skinTone: '#ffcd94' },
      hair: { color: '#4a2b18', style: 'classic_spiky' },
      face: { eyeColor: '#00CDE8', eyeGlow: true },
      clothing: {
        outfit: 'hoodie',
        primaryColor: '#191d1c',
        secondaryColor: '#00CDE8',
        bootColor: '#00CDE8',
        wristbandColor: '#00CDE8',
        armor: 'none',
      },
      accessories: { headphones: true, headphonesColor: '#00CDE8', glasses: 'none', headwear: 'none' },
    },
  },
  {
    id: 'diamond_warrior',
    name: 'Diamond Knight CHASE',
    desc: 'Forged diamond chestplate, diamond helmet & cyan power aura',
    config: {
      body: { skinTone: '#ffcd94' },
      hair: { color: '#171717', style: 'classic_spiky' },
      face: { eyeColor: '#00E5FF', eyeGlow: true },
      clothing: {
        outfit: 'armor',
        primaryColor: '#00E5FF',
        secondaryColor: '#00A8A8',
        bootColor: '#00E5FF',
        wristbandColor: '#00E5FF',
        armor: 'diamond',
      },
      accessories: { headphones: true, headphonesColor: '#00E5FF', glasses: 'none', headwear: 'none' },
      effects: { aura: 'cyan', glowIntensity: 0.8 },
    },
  },
  {
    id: 'netherite_hero',
    name: 'Netherite Master',
    desc: 'Heavy netherite armor with deep purple/crimson accents and nether aura',
    config: {
      body: { skinTone: '#ffcd94' },
      hair: { color: '#27222c', style: 'short_spiky' },
      face: { eyeColor: '#A640FF', eyeGlow: true },
      clothing: {
        outfit: 'armor',
        primaryColor: '#27222c',
        secondaryColor: '#A640FF',
        bootColor: '#27222c',
        wristbandColor: '#A640FF',
        armor: 'netherite',
      },
      accessories: { headphones: true, headphonesColor: '#A640FF', glasses: 'none', headwear: 'none' },
      effects: { aura: 'purple', glowIntensity: 1.0 },
    },
  },
  {
    id: 'redstone_engineer',
    name: 'Redstone Engineer',
    desc: 'Tech-infused crimson red hoodie with circuitry details & golden headset',
    config: {
      body: { skinTone: '#f1c27d' },
      hair: { color: '#171717', style: 'wild_messy' },
      face: { eyeColor: '#FF5555', eyeGlow: true },
      clothing: {
        outfit: 'hoodie',
        primaryColor: '#991b1b',
        secondaryColor: '#FF5555',
        bootColor: '#dc2626',
        wristbandColor: '#FF5555',
        armor: 'none',
      },
      accessories: { headphones: true, headphonesColor: '#FFD700', glasses: 'cyber_visor', headwear: 'none' },
      effects: { aura: 'nether', glowIntensity: 0.6 },
    },
  },
  {
    id: 'steve_classic',
    name: 'Classic Explorer',
    desc: 'Classic Minecraft adventurer cyan shirt, dark jeans, and boots',
    config: {
      body: { skinTone: '#c68642' },
      hair: { color: '#3d2314', style: 'smooth' },
      face: { eyeColor: '#1d4ed8', eyeGlow: false },
      clothing: {
        outfit: 'casual',
        primaryColor: '#00A8A8',
        secondaryColor: '#2C3A8A',
        bootColor: '#78350f',
        wristbandColor: '#00A8A8',
        armor: 'none',
      },
      accessories: { headphones: false, headphonesColor: '#00CFFF', glasses: 'none', headwear: 'none' },
      effects: { aura: 'none', glowIntensity: 0.0 },
    },
  },
  {
    id: 'cyber_voxel',
    name: 'Cyberpunk Voxel',
    desc: 'Neon matrix hoodie with glowing visor and holographic aura',
    config: {
      body: { skinTone: '#ffcd94' },
      hair: { color: '#0f172a', style: 'upright_spikes' },
      face: { eyeColor: '#10b981', eyeGlow: true },
      clothing: {
        outfit: 'hoodie',
        primaryColor: '#0f172a',
        secondaryColor: '#10b981',
        bootColor: '#10b981',
        wristbandColor: '#10b981',
        armor: 'none',
      },
      accessories: { headphones: true, headphonesColor: '#10b981', glasses: 'cyber_visor', headwear: 'none' },
      effects: { aura: 'emerald', glowIntensity: 1.2 },
    },
  },
];

export const TRANSFORMATION_PRESETS: Record<TransformationForm, Partial<CharacterConfig>> = {
  base: {
    transformation: 'base',
    hair: {
      style: 'classic_spiky',
      color: '#171717',
      length: 1.2,
      accessory: 'none',
      glow: false,
      metallic: false,
      auraIntensity: 0.0,
    },
    face: {
      eyeShape: 'anime_classic',
      eyeSize: 1.0,
      eyeColor: '#1e293b',
      eyeGlow: false,
      eyeSpacing: 1.0,
      eyebrows: 'sharp',
      mouthShape: 'confident',
      expression: 'confident',
    },
    effects: {
      aura: 'none',
      auraColor: '#ffffff',
      particles: 'none',
      outlineColor: '#000000',
      glowIntensity: 0.0,
      lightning: false,
      energyRings: false,
      groundShockwaves: false,
    },
  },
  golden: {
    transformation: 'golden',
    hair: {
      style: 'upright_spikes',
      color: '#facc15', // Blazing Super Saiyan Gold
      length: 1.35,
      accessory: 'none',
      glow: true,
      metallic: true,
      auraIntensity: 1.2,
    },
    face: {
      eyeShape: 'anime_fierce',
      eyeSize: 1.05,
      eyeColor: '#10b981', // Emerald Green eyes
      eyeGlow: true,
      eyeSpacing: 1.0,
      eyebrows: 'fierce',
      mouthShape: 'smirk',
      expression: 'fierce',
    },
    effects: {
      aura: 'golden',
      auraColor: '#eab308',
      particles: 'lightning',
      outlineColor: '#fde047',
      glowIntensity: 1.3,
      lightning: true,
      energyRings: true,
      groundShockwaves: true,
    },
  },
  blue: {
    transformation: 'blue',
    hair: {
      style: 'upright_spikes',
      color: '#06b6d4', // Divine Cyan / Super Saiyan Blue
      length: 1.35,
      accessory: 'none',
      glow: true,
      metallic: true,
      auraIntensity: 1.5,
    },
    face: {
      eyeShape: 'anime_focused',
      eyeSize: 1.0,
      eyeColor: '#38bdf8', // Luminous Cyan Eyes
      eyeGlow: true,
      eyeSpacing: 1.0,
      eyebrows: 'determined',
      mouthShape: 'serious',
      expression: 'focused',
    },
    effects: {
      aura: 'blue',
      auraColor: '#06b6d4',
      particles: 'ki_orbs',
      outlineColor: '#67e8f9',
      glowIntensity: 1.5,
      lightning: true,
      energyRings: true,
      groundShockwaves: true,
    },
  },
  crimson: {
    transformation: 'crimson',
    hair: {
      style: 'wild_messy',
      color: '#ef4444', // Fiery Red God / Kaioken
      length: 1.25,
      accessory: 'none',
      glow: true,
      metallic: false,
      auraIntensity: 1.4,
    },
    face: {
      eyeShape: 'anime_classic',
      eyeSize: 1.05,
      eyeColor: '#dc2626', // Ruby Red Eyes
      eyeGlow: true,
      eyeSpacing: 1.0,
      eyebrows: 'sharp',
      mouthShape: 'confident',
      expression: 'confident',
    },
    effects: {
      aura: 'crimson',
      auraColor: '#f43f5e',
      particles: 'flame_sparks',
      outlineColor: '#fda4af',
      glowIntensity: 1.4,
      lightning: false,
      energyRings: true,
      groundShockwaves: true,
    },
  },
  silver: {
    transformation: 'silver',
    hair: {
      style: 'wild_messy',
      color: '#e2e8f0', // Ultra Instinct Platinum Silver
      length: 1.4,
      accessory: 'none',
      glow: true,
      metallic: true,
      auraIntensity: 1.8,
    },
    face: {
      eyeShape: 'anime_focused',
      eyeSize: 1.0,
      eyeColor: '#94a3b8', // Silver Divine Irises
      eyeGlow: true,
      eyeSpacing: 1.0,
      eyebrows: 'sharp',
      mouthShape: 'neutral',
      expression: 'calm',
    },
    effects: {
      aura: 'silver',
      auraColor: '#cbd5e1',
      particles: 'cosmic_stardust',
      outlineColor: '#ffffff',
      glowIntensity: 1.8,
      lightning: true,
      energyRings: true,
      groundShockwaves: true,
    },
  },
  custom: {},
};

export const HAIRSTYLES = [
  { id: 'classic_spiky', name: 'Classic Spiky', desc: 'Iconic anime martial artist bangs and crown spikes' },
  { id: 'short_spiky', name: 'Short Spiky', desc: 'Compact, aggressive sharp combat spikes' },
  { id: 'long_spiky', name: 'Long Spiky', desc: 'Extended flowing warrior hair with sweeping side locks' },
  { id: 'wild_messy', name: 'Wild Messy', desc: 'High-energy untamed spikes pointing dynamically' },
  { id: 'upright_spikes', name: 'Upright Ascended', desc: 'Vertically surging spikes charged with ki power' },
  { id: 'backward_spikes', name: 'Swept Back', desc: 'Aerodynamic wind-blown anime hero spikes' },
  { id: 'smooth', name: 'Sleek Martial', desc: 'Calm flowing stylish hair for relaxed training' },
];

export const OUTFITS = [
  { id: 'orange_gi', name: 'Classic Orange Gi', desc: 'Iconic orange martial arts gi with navy undershirt & sash' },
  { id: 'blue_gi', name: 'Royal Blue Uniform', desc: 'Deep cobalt warrior gi with white sash & wrist wraps' },
  { id: 'red_gi', name: 'Crimson Dragon Dogi', desc: 'Fiery crimson fighting gi with black belt' },
  { id: 'black_gi', name: 'Shadow Shinobi Gi', desc: 'Stealth black training uniform with golden emblems' },
  { id: 'white_gi', name: 'Master Hermit Dogi', desc: 'Pure white grandmaster uniform with crimson sash' },
  { id: 'saiyan_armor', name: 'Battle Armor', desc: 'Segmented warrior battle chestplate with flexible ribbing' },
  { id: 'energy_suit', name: 'Cyber Training Suit', desc: 'Form-fitting ki compression suit with neon energy conduits' },
  { id: 'hoodie', name: 'Street Fighter Hoodie', desc: 'Modern casual streetwear hoodie with jeans' },
];

export const SKIN_TONES = [
  '#ffcd94', '#ffdbac', '#f1c27d', '#e0ac69', '#c68642', '#8d5524', '#5c3818', '#382312'
];

export const EYE_COLORS = [
  '#1e293b', '#10b981', '#06b6d4', '#3b82f6', '#ef4444', '#f59e0b', '#94a3b8', '#8b5cf6', '#ec4899', '#ffffff'
];

export const HAIR_COLORS = [
  '#171717', '#3d2314', '#facc15', '#fef08a', '#06b6d4', '#1d4ed8', '#ef4444', '#e2e8f0', '#ffffff', '#a855f7'
];

export const AURA_COLORS = [
  '#facc15', '#06b6d4', '#ef4444', '#cbd5e1', '#a855f7', '#10b981', '#f97316', '#ec4899'
];

export const CLOTHING_COLORS = [
  '#ea580c', '#1e3a8a', '#dc2626', '#171717', '#ffffff', '#eab308', '#0284c7', '#16a34a', '#9333ea', '#475569'
];

export const EXPRESSIONS = [
  { id: 'confident', name: 'Confident', desc: 'Smirking hero ready for battle' },
  { id: 'happy', name: 'Happy', desc: 'Friendly smiling anime warrior' },
  { id: 'fierce', name: 'Fierce / Battle', desc: 'Sharp focused combat expression' },
  { id: 'focused', name: 'Focused', desc: 'Determined martial artist gaze' },
  { id: 'surprised', name: 'Surprised', desc: 'Wide-eyed anime expression' },
  { id: 'thinking', name: 'Thinking', desc: 'Analyzing combat strategy' },
  { id: 'sleepy', name: 'Sleepy', desc: 'Relaxed post-training rest' },
];

export const EYEBROW_STYLES = [
  { id: 'sharp', name: 'Sharp Angle', desc: 'Classic determined hero brows' },
  { id: 'fierce', name: 'Fierce Combat', desc: 'Steep battle-ready furrowed brows' },
  { id: 'determined', name: 'Determined', desc: 'Steely focused warrior focus' },
  { id: 'calm', name: 'Calm Master', desc: 'Tranquil martial arts master' },
];

