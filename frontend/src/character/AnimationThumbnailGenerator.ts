import { SkinViewer } from 'skinview3d';
import * as THREE from 'three';
import { AssistantState, CharacterConfig } from '../types';
import { generateChaseMinecraftSkin } from './CharacterSkinManager';
import { ChaseCharacterAnimator } from './CharacterAnimator';

const POSE_TIMESTAMPS: Record<string, number> = {
  idle: 0.2,
  walking: 0.45,
  running: 0.35,
  jumping: 0.15,
  sneaking: 0.5,
  sitting: 0.5,
  thinking: 0.3,
  speaking: 0.4,
  listening: 0.3,
  happy: 0.3,
  sleeping: 0.4,
  waking: 0.3,
  interacting: 0.5,
};

const thumbnailCache = new Map<string, Record<string, string>>();

/**
 * Generates crisp rendered 3D pose thumbnails for all Sample Animation cards
 * using ONE temporary offscreen SkinViewer rig (avoiding 13 permanent WebGL contexts).
 */
export async function generateSampleAnimationThumbnails(
  config: CharacterConfig,
  states: AssistantState[]
): Promise<Record<string, string>> {
  const cacheKey = JSON.stringify({
    skin: config.customSkinTexture || '',
    st: config.body?.skinTone,
    hr: config.hair?.color,
    ey: config.face?.eyeColor,
    pr: config.clothing?.primaryColor,
    sc: config.clothing?.secondaryColor,
    bt: config.clothing?.bootColor,
    hp: config.accessories?.headphones,
    hpc: config.accessories?.headphonesColor,
    mt: config.modelType,
  });

  if (thumbnailCache.has(cacheKey)) {
    return thumbnailCache.get(cacheKey)!;
  }

  const canvas = document.createElement('canvas');
  canvas.width = 112;
  canvas.height = 128;

  const viewer = new SkinViewer({
    canvas,
    width: 112,
    height: 128,
    fov: 38,
    zoom: 0.72,
    enableControls: false,
    preserveDrawingBuffer: true,
  });
  viewer.renderPaused = true;
  viewer.background = null;
  viewer.controls.target.set(0, -1, 0);
  viewer.controls.update();

  // Attach blocky cyan headphones if enabled
  if (config.accessories?.headphones !== false) {
    const accentHex = config.accessories?.headphonesColor || '#00CDE8';
    const darkMat = new THREE.MeshStandardMaterial({ color: '#141917' });
    const cyanMat = new THREE.MeshStandardMaterial({ color: accentHex, emissive: accentHex, emissiveIntensity: 0.25 });
    const band = new THREE.Mesh(new THREE.BoxGeometry(9.0, 1.2, 2.2), darkMat);
    band.position.set(0, 8.4, 0);
    const lCup = new THREE.Mesh(new THREE.BoxGeometry(1.2, 3.6, 3.6), cyanMat);
    lCup.position.set(4.5, 4.0, 0);
    const rCup = new THREE.Mesh(new THREE.BoxGeometry(1.2, 3.6, 3.6), cyanMat);
    rCup.position.set(-4.5, 4.0, 0);
    viewer.playerObject.skin.head.add(band as any, lCup as any, rCup as any);
  }

  const skinUrl = generateChaseMinecraftSkin(config);
  await viewer.loadSkin(skinUrl, { model: config.modelType || 'default' });

  const animator = new ChaseCharacterAnimator();
  viewer.animation = animator;

  const results: Record<string, string> = {};
  for (const st of states) {
    animator.setState(st);
    animator.progress = POSE_TIMESTAMPS[st] ?? 0.3;
    animator.update(viewer.playerObject, 0.03);

    // Slight 3/4 view angle so limb stride & pose read clearly on thumbnails
    viewer.playerObject.rotation.y =
      st === 'walking' || st === 'running' || st === 'sneaking'
        ? 0.55
        : st === 'sleeping'
        ? 0.75
        : 0.25;

    viewer.render();
    results[st] = canvas.toDataURL('image/png');
  }

  viewer.dispose();
  thumbnailCache.set(cacheKey, results);
  return results;
}
