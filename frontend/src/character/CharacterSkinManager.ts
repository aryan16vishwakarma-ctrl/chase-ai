import { CharacterConfig } from '../types';

/**
 * Generates a crisp 64x64 standard Minecraft Java Edition skin PNG Data URL
 * from a CHASE CharacterConfig (including outer hoodie layer).
 */
export function generateChaseMinecraftSkin(config: CharacterConfig): string {
  if (config.customSkinTexture) {
    return config.customSkinTexture;
  }

  const canvas = document.createElement('canvas');
  canvas.width = 64;
  canvas.height = 64;
  const ctx = canvas.getContext('2d')!;
  ctx.imageSmoothingEnabled = false;

  const skin = config.body?.skinTone || '#FFCD94';
  const skinShade = shadeHex(skin, -18);
  const hair = config.hair?.color || '#4A2B18';
  const hairLight = shadeHex(hair, 18);
  const hairDark = shadeHex(hair, -18);
  const eye = config.face?.eyeColor || '#00CDE8';
  const hoodie = config.clothing?.primaryColor || '#191D1C';
  const hoodieLight = shadeHex(hoodie, 16);
  const hoodieDark = shadeHex(hoodie, -14);
  const accent = config.clothing?.secondaryColor || '#00CDE8';
  const shoe = config.clothing?.bootColor || '#00CDE8';
  const trousers = '#161918';
  const trousersLight = '#242927';

  const px = (x: number, y: number, w: number, h: number, col: string) => {
    ctx.fillStyle = col;
    ctx.fillRect(x, y, w, h);
  };

  // ================= HEAD (8x8x8) =================
  // Top (8,0,8,8), Bottom (16,0,8,8), Right (0,8,8,8), Front (8,8,8,8), Left (16,8,8,8), Back (24,8,8,8)
  px(8, 0, 8, 8, hair);
  px(9, 1, 3, 2, hairLight);
  px(12, 4, 3, 2, hairDark);
  px(16, 0, 8, 8, skinShade);
  px(0, 8, 8, 8, skin);
  px(8, 8, 8, 8, skin);
  px(16, 8, 8, 8, skin);
  px(24, 8, 8, 8, hair);
  px(25, 10, 6, 4, hairDark);

  // Side hair over ears
  px(0, 8, 8, 4, hair);
  px(0, 12, 2, 2, hairDark);
  px(16, 8, 8, 4, hair);
  px(22, 12, 2, 2, hairDark);

  // Face front (8..15, 8..15): hair fringe, eyebrows, blue pixel eyes, mouth
  px(8, 8, 8, 2, hair);
  px(8, 10, 2, 1, hairLight);
  px(14, 10, 2, 1, hairDark);
  // Eyebrows
  px(9, 11, 2, 1, hairDark);
  px(13, 11, 2, 1, hairDark);
  // Left & Right Eyes (white sclera + cyan iris + pupil)
  px(9, 12, 1, 1, '#FFFFFF');
  px(10, 12, 1, 1, eye);
  px(14, 12, 1, 1, '#FFFFFF');
  px(13, 12, 1, 1, eye);
  // Subtle nose & confident smile
  px(11, 13, 2, 1, skinShade);
  px(11, 14, 2, 1, '#B37352');

  // Head Outer Layer (32,0) — spiky hair overlay
  px(40, 0, 8, 8, hairLight);
  px(40, 8, 8, 2, hair);
  px(41, 10, 2, 1, hair);
  px(44, 10, 1, 1, hairLight);
  px(56, 8, 8, 6, hair);

  // ================= TORSO (8x12x4) =================
  // Top(20,16,8,4), Bottom(28,16,8,4), Right(16,20,4,12), Front(20,20,8,12), Left(28,20,4,12), Back(32,20,8,12)
  px(20, 16, 8, 4, hoodieDark);
  px(28, 16, 8, 4, hoodieDark);
  px(16, 20, 4, 12, hoodie);
  px(20, 20, 8, 12, hoodie);
  px(28, 20, 4, 12, hoodie);
  px(32, 20, 8, 12, hoodie);

  // Neck V & Cyan Hoodie Strings on Front (20..27, 20..31)
  px(23, 20, 2, 1, skinShade);
  px(22, 21, 1, 3, accent);
  px(25, 21, 1, 3, accent);

  // Signature Cyan Letter 'C' Emblem on chest (4x5 pixels inside chest)
  px(22, 24, 4, 1, accent); // top
  px(22, 25, 1, 3, accent); // spine
  px(22, 28, 4, 1, accent); // bottom
  px(25, 25, 1, 1, '#90F4FF'); // tip highlight

  // Hoodie waist trim & pockets
  px(20, 30, 8, 1, hoodieLight);
  px(20, 31, 8, 1, accent);
  px(16, 31, 4, 1, accent);
  px(28, 31, 4, 1, accent);
  px(32, 31, 8, 1, accent);

  // Back hood accent
  px(33, 20, 6, 4, hoodieLight);
  px(34, 21, 4, 2, accent);

  // ================= RIGHT ARM (4x12x4) at (40,16) =================
  px(44, 16, 4, 4, hoodieLight);
  px(48, 16, 4, 4, skin);
  px(40, 20, 16, 9, hoodie);
  // Cyan cuff stripe
  px(40, 28, 16, 1, accent);
  // Hand (bottom 3 rows)
  px(40, 29, 16, 3, skin);
  px(44, 29, 4, 3, skinShade);

  // ================= LEFT ARM (4x12x4) at (32,48) =================
  px(36, 48, 4, 4, hoodieLight);
  px(40, 48, 4, 4, skin);
  px(32, 52, 16, 9, hoodie);
  // Cyan cuff stripe
  px(32, 60, 16, 1, accent);
  // Hand
  px(32, 61, 16, 3, skin);
  px(36, 61, 4, 3, skinShade);

  // ================= RIGHT LEG (4x12x4) at (0,16) =================
  px(4, 16, 4, 4, trousers);
  px(8, 16, 4, 4, '#252B29');
  px(0, 20, 16, 9, trousers);
  px(4, 21, 2, 7, trousersLight);
  // Cyan & White Sneaker (rows 29..31)
  px(0, 29, 16, 2, shoe);
  px(4, 29, 2, 1, '#FFFFFF');
  px(0, 31, 16, 1, '#F5F5F5');
  px(8, 16, 4, 4, '#252B29');

  // ================= LEFT LEG (4x12x4) at (16,48) =================
  px(20, 48, 4, 4, trousers);
  px(24, 48, 4, 4, '#252B29');
  px(16, 52, 16, 9, trousers);
  px(20, 53, 2, 7, trousersLight);
  // Cyan & White Sneaker (rows 61..63)
  px(16, 61, 16, 2, shoe);
  px(20, 61, 2, 1, '#FFFFFF');
  px(16, 63, 16, 1, '#F5F5F5');

  return canvas.toDataURL('image/png');
}

function shadeHex(hex: string, amount: number): string {
  const clean = hex.replace('#', '');
  if (clean.length !== 6) return hex;
  const num = parseInt(clean, 16);
  const r = Math.max(0, Math.min(255, ((num >> 16) & 0xff) + amount));
  const g = Math.max(0, Math.min(255, ((num >> 8) & 0xff) + amount));
  const b = Math.max(0, Math.min(255, (num & 0xff) + amount));
  return `#${((1 << 24) + (r << 16) + (g << 8) + b).toString(16).slice(1)}`;
}
