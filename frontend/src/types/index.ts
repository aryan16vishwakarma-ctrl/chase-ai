// TypeScript Interfaces for CHASE Desktop AI Assistant

export type AssistantState =
  | 'idle'
  | 'listening'
  | 'thinking'
  | 'speaking'
  | 'success'
  | 'error'
  | 'walking'
  | 'running'
  | 'jumping'
  | 'sneaking'
  | 'landing'
  | 'turning'
  | 'sleeping'
  | 'greeting'
  | 'powerup'
  | 'victory'
  | 'celebrating'
  | 'sitting'
  | 'waking'
  | 'happy'
  | 'interacting';

export type TransformationForm =
  | 'base'
  | 'golden'
  | 'blue'
  | 'crimson'
  | 'silver'
  | 'custom';

export interface CharacterBodyConfig {
  height: number;
  headSize: number;
  bodyWidth: number;
  armLength: number;
  legLength: number;
  skinTone: string;
  bodyTexture: string;
  muscleDefinition?: number;
  shoulderWidth?: number;
  armSize?: number;
  legSize?: number;
}

export interface CharacterFaceConfig {
  eyeShape: string;
  eyeSize: number;
  eyeColor: string;
  eyeGlow: boolean;
  eyeSpacing: number;
  eyebrows: string;
  mouthShape: string;
  expression: string;
}

export interface CharacterHairConfig {
  style: string;
  color: string;
  length: number;
  accessory: string;
  glow?: boolean;
  metallic?: boolean;
  auraIntensity?: number;
}

export interface CharacterClothingConfig {
  outfit: string;
  primaryColor: string;
  secondaryColor: string;
  armor: string;
  wristbandColor?: string;
  sashColor?: string;
  bootColor?: string;
  material?: string;
}

export interface CharacterAccessoriesConfig {
  glasses: string;
  headwear: string;
  headphones: boolean;
  headphonesColor: string;
  backpack: boolean;
  watch: boolean;
  scarf: boolean;
}

export interface CharacterEffectsConfig {
  aura: string;
  particles: string;
  outlineColor: string;
  glowIntensity: number;
  lightning?: boolean;
  energyRings?: boolean;
  groundShockwaves?: boolean;
  auraColor?: string;
}

export interface CharacterConfig {
  characterType?: 'voxel' | 'anime';
  modelType?: 'default' | 'slim';
  skinPreset?: string;
  biome?: 'plains' | 'forest' | 'village' | 'jungle' | 'mountains' | 'sunset' | 'night' | 'cave' | 'snow';
  animationSpeed?: 'slow' | 'normal' | 'fast';
  desktopSize?: 'small' | 'medium' | 'large';
  desktopPosition?: 'free' | 'dock_left' | 'dock_right' | 'dock_bottom';
  opacity?: number;
  soundEffects?: boolean;
  customSkinTexture?: string;
  transformation?: TransformationForm;
  body: CharacterBodyConfig;
  face: CharacterFaceConfig;
  hair: CharacterHairConfig;
  clothing: CharacterClothingConfig;
  accessories: CharacterAccessoriesConfig;
  effects: CharacterEffectsConfig;
}

export interface CharacterPreset {
  id: number;
  name: string;
  config: CharacterConfig;
  is_active: boolean;
  updated_at?: string;
}

export interface Message {
  id: string;
  role: 'user' | 'assistant' | 'system' | 'tool';
  content: string;
  tool_calls?: any[];
  tool_results?: any[];
  created_at?: string;
}

export interface Conversation {
  id: string;
  title: string;
  created_at: string;
  updated_at: string;
  message_count?: number;
}

export interface MemoryItem {
  id: number;
  key: string;
  value: string;
  category: string;
  importance: number;
  created_at?: string;
  updated_at?: string;
}

export interface CompanyProfile {
  id: number;
  name: string;
  address?: string;
  phone?: string;
  email?: string;
  gstin?: string;
  bank_name?: string;
  account_number?: string;
  ifsc_swift?: string;
  invoice_prefix: string;
  default_tax_rate: number;
  payment_terms?: string;
}

export interface Customer {
  id: number;
  name: string;
  email?: string;
  phone?: string;
  address?: string;
  gstin?: string;
  notes?: string;
  created_at?: string;
}

export interface InvoiceItem {
  id?: number;
  description: string;
  quantity: number;
  unit_price: number;
  discount_percent: number;
  tax_rate: number;
  amount: number;
}

export interface Invoice {
  id: number;
  invoice_number: string;
  date: string;
  due_date: string;
  customer_id: number;
  customer_name?: string;
  subtotal: number;
  tax_amount: number;
  tax_rate: number;
  discount_amount: number;
  grand_total: number;
  status: 'Draft' | 'Sent' | 'Paid' | 'Overdue' | 'Cancelled';
  pdf_path?: string;
  items_count?: number;
}

export interface SystemTelemetry {
  battery: {
    percent: number;
    power_plugged: boolean;
    has_battery: boolean;
  };
  cpu_usage: number;
  ram_usage_percent: number;
  ram_used_gb: number;
  ram_total_gb: number;
  current_time: string;
  current_date: string;
  os_version: string;
}

export interface HardwareInfo {
  os: string;
  cpu_name: string;
  cpu_cores: number;
  cpu_threads: number;
  cpu_usage_percent: number;
  total_ram_gb: number;
  available_ram_gb: number;
  ram_usage_percent: number;
  recommended_model: string;
  model_tier: string;
  model_note: string;
  candidate_models: Array<{
    id: string;
    name: string;
    vram: string;
    desc: string;
  }>;
}

export interface ActivityLog {
  id: number;
  action_type: string;
  description: string;
  status: string;
  created_at: string;
}

