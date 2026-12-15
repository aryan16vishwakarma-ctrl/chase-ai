import React, { useEffect, useRef } from 'react';
import { SkinViewer } from 'skinview3d';
import * as THREE from 'three';
import { AssistantState, CharacterConfig } from '../types';
import { generateChaseMinecraftSkin } from './CharacterSkinManager';
import { ChaseCharacterAnimator } from './CharacterAnimator';

export type VoxelBiome =
  | 'plains'
  | 'forest'
  | 'village'
  | 'jungle'
  | 'mountains'
  | 'sunset'
  | 'night'
  | 'cave'
  | 'snow';

interface CharacterRendererProps {
  config: CharacterConfig;
  state?: AssistantState;
  enableOrbit?: boolean;
  rotationAngle?: number;
  zoomLevel?: number;
  showPedestal?: boolean;
  transparentBackground?: boolean;
  biome?: VoxelBiome;
  className?: string;
  onClick?: () => void;
  paused?: boolean;
}

export const CharacterRenderer: React.FC<CharacterRendererProps> = ({
  config,
  state = 'idle',
  enableOrbit = true,
  rotationAngle = 0,
  zoomLevel = 0.7,
  showPedestal = true,
  transparentBackground = false,
  biome = 'plains',
  className = 'w-full h-full',
  onClick,
  paused = false,
}) => {
  const containerRef = useRef<HTMLDivElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const viewerRef = useRef<SkinViewer | null>(null);
  const animatorRef = useRef<ChaseCharacterAnimator | null>(null);
  const headsetGroupRef = useRef<THREE.Group | null>(null);
  const scenePropsRef = useRef<THREE.Group | null>(null);
  const statusPropRef = useRef<THREE.Group | null>(null);

  // Initialize SkinViewer once
  useEffect(() => {
    const canvas = canvasRef.current;
    const container = containerRef.current;
    if (!canvas || !container) return;

    const w = Math.max(container.clientWidth, 180);
    const h = Math.max(container.clientHeight, 180);

    const viewer = new SkinViewer({
      canvas,
      width: w,
      height: h,
      fov: 38,
      zoom: zoomLevel,
      preserveDrawingBuffer: false,
      enableControls: enableOrbit,
    });

    viewer.controls.enablePan = false;
    viewer.controls.enableZoom = enableOrbit;
    viewer.controls.enableRotate = enableOrbit;
    viewer.controls.minDistance = 28;
    viewer.controls.maxDistance = 88;
    viewer.controls.target.set(0, -1, 0);
    viewer.controls.update();

    const animator = new ChaseCharacterAnimator();
    animator.setState(state);
    viewer.animation = animator;

    // Group for voxel biome pedestal & trees
    const propsGroup = new THREE.Group();
    viewer.scene.add(propsGroup as any);
    scenePropsRef.current = propsGroup;

    // Group for status props (?, Zzz, laptop)
    const statusGroup = new THREE.Group();
    viewer.scene.add(statusGroup as any);
    statusPropRef.current = statusGroup;

    // Blocky Cyan Headphones attached directly to skin.head bone
    const hsGroup = new THREE.Group();
    viewer.playerObject.skin.head.add(hsGroup as any);
    headsetGroupRef.current = hsGroup;

    viewerRef.current = viewer;
    animatorRef.current = animator;

    // ResizeObserver for responsive canvas sizing
    const ro = new ResizeObserver((entries) => {
      for (const entry of entries) {
        const nw = Math.max(Math.floor(entry.contentRect.width), 100);
        const nh = Math.max(Math.floor(entry.contentRect.height), 100);
        viewer.setSize(nw, nh);
      }
    });
    ro.observe(container);

    // Pause GPU loop when browser tab is hidden
    const onVisibility = () => {
      if (viewerRef.current) {
        viewerRef.current.renderPaused = document.hidden || paused;
      }
    };
    document.addEventListener('visibilitychange', onVisibility);

    return () => {
      document.removeEventListener('visibilitychange', onVisibility);
      ro.disconnect();
      viewer.dispose();
      viewerRef.current = null;
      animatorRef.current = null;
    };
  }, []);

  // Update skin texture & model type
  useEffect(() => {
    const viewer = viewerRef.current;
    if (!viewer) return;
    const skinUrl = generateChaseMinecraftSkin(config);
    viewer.loadSkin(skinUrl, { model: config.modelType || 'default' });
  }, [
    config.customSkinTexture,
    config.modelType,
    config.body?.skinTone,
    config.hair?.color,
    config.face?.eyeColor,
    config.clothing?.primaryColor,
    config.clothing?.secondaryColor,
    config.clothing?.bootColor,
  ]);

  // Update Headphone attachment
  useEffect(() => {
    const hs = headsetGroupRef.current;
    if (!hs) return;
    hs.clear();
    if (config.accessories?.headphones !== false) {
      const accentHex = config.accessories?.headphonesColor || '#00CDE8';
      const darkMat = new THREE.MeshStandardMaterial({ color: '#141917', roughness: 0.8 });
      const cyanMat = new THREE.MeshStandardMaterial({
        color: accentHex,
        emissive: accentHex,
        emissiveIntensity: 0.25,
        roughness: 0.4,
      });

      const band = new THREE.Mesh(new THREE.BoxGeometry(9.0, 1.2, 2.2), darkMat);
      band.position.set(0, 8.4, 0);
      hs.add(band);

      const leftCup = new THREE.Mesh(new THREE.BoxGeometry(1.2, 3.6, 3.6), cyanMat);
      leftCup.position.set(4.5, 4.0, 0);
      hs.add(leftCup);

      const rightCup = new THREE.Mesh(new THREE.BoxGeometry(1.2, 3.6, 3.6), cyanMat);
      rightCup.position.set(-4.5, 4.0, 0);
      hs.add(rightCup);

      const boom = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.5, 3.4), darkMat);
      boom.position.set(-4.5, 2.2, 1.8);
      hs.add(boom);

      const micTip = new THREE.Mesh(new THREE.BoxGeometry(1.4, 0.8, 1.0), cyanMat);
      micTip.position.set(-3.8, 2.2, 3.6);
      hs.add(micTip);
    }
  }, [config.accessories?.headphones, config.accessories?.headphonesColor]);

  // Update animation state & speed
  useEffect(() => {
    const animator = animatorRef.current;
    const viewer = viewerRef.current;
    if (!animator || !viewer) return;
    animator.setState(state);
    const speedMult =
      config.animationSpeed === 'slow' ? 0.65 : config.animationSpeed === 'fast' ? 1.45 : 1.0;
    animator.speed = speedMult;

    // Contextual status props
    const sGroup = statusPropRef.current;
    if (sGroup) {
      sGroup.clear();
      if (state === 'thinking') {
        const gold = new THREE.MeshStandardMaterial({ color: '#EBC33F', emissive: '#EBC33F', emissiveIntensity: 0.4 });
        const top = new THREE.Mesh(new THREE.BoxGeometry(3.2, 1.2, 1.2), gold);
        top.position.set(0, 22, 0);
        const mid = new THREE.Mesh(new THREE.BoxGeometry(1.2, 1.8, 1.2), gold);
        mid.position.set(1, 20.5, 0);
        const dot = new THREE.Mesh(new THREE.BoxGeometry(1.2, 1.2, 1.2), gold);
        dot.position.set(0, 18.2, 0);
        sGroup.add(top, mid, dot);
      } else if (state === 'sitting' || state === 'interacting') {
        const caseMat = new THREE.MeshStandardMaterial({ color: '#252B29' });
        const screenMat = new THREE.MeshStandardMaterial({
          color: '#00CDE8',
          emissive: '#00CDE8',
          emissiveIntensity: 0.45,
        });
        const base = new THREE.Mesh(new THREE.BoxGeometry(8, 0.8, 5), caseMat);
        base.position.set(0, -8.5, 8.5);
        const lid = new THREE.Mesh(new THREE.BoxGeometry(8, 5, 0.6), caseMat);
        lid.position.set(0, -6.2, 11.0);
        lid.rotation.x = -0.2;
        const glow = new THREE.Mesh(new THREE.BoxGeometry(6.8, 3.8, 0.2), screenMat);
        glow.position.set(0, -6.2, 10.7);
        glow.rotation.x = -0.2;
        sGroup.add(base, lid, glow);
      }
    }
  }, [state, config.animationSpeed]);

  // Update rotation angle & zoom level
  useEffect(() => {
    const viewer = viewerRef.current;
    if (!viewer) return;
    viewer.playerObject.rotation.y = rotationAngle;
    viewer.zoom = zoomLevel;
  }, [rotationAngle, zoomLevel]);

  // Update Biome Scene & Pedestal
  useEffect(() => {
    const viewer = viewerRef.current;
    const props = scenePropsRef.current;
    if (!viewer || !props) return;
    props.clear();

    const paletteMap: Record<
      VoxelBiome,
      { sky: string | null; top: string; dirt: string; leaf: string; sun: string }
    > = {
      plains: { sky: '#6EB5FF', top: '#539C24', dirt: '#805332', leaf: '#328C08', sun: '#FFF8DB' },
      forest: { sky: '#5DA6F0', top: '#3B7D19', dirt: '#694429', leaf: '#193516', sun: '#E6F5D8' },
      village: { sky: '#7AC2FF', top: '#539C24', dirt: '#B18A50', leaf: '#448E22', sun: '#FFF2A6' },
      jungle: { sky: '#56B8D4', top: '#43AD22', dirt: '#734B2D', leaf: '#267814', sun: '#F2FFE0' },
      mountains: { sky: '#8ABCE6', top: '#686868', dirt: '#494E4D', leaf: '#365E2B', sun: '#FFFFFF' },
      sunset: { sky: '#D97B48', top: '#539C24', dirt: '#805332', leaf: '#2D6114', sun: '#FFAD5E' },
      night: { sky: '#10182E', top: '#244A18', dirt: '#3D291C', leaf: '#152E12', sun: '#94A3B8' },
      cave: { sky: '#141917', top: '#464C4A', dirt: '#252B29', leaf: '#328C08', sun: '#EBC33F' },
      snow: { sky: '#B8DDF7', top: '#F5F5F5', dirt: '#805332', leaf: '#2F593A', sun: '#FFFFFF' },
    };

    const pal = paletteMap[biome] || paletteMap.plains;
    viewer.background = transparentBackground ? null : pal.sky;

    if (showPedestal) {
      // Grass / stone pedestal block under player soles (soles at y = -16)
      const dirtMat = new THREE.MeshStandardMaterial({ color: pal.dirt, roughness: 0.95 });
      const topMat = new THREE.MeshStandardMaterial({ color: pal.top, roughness: 0.88 });
      const stoneMat = new THREE.MeshStandardMaterial({ color: '#686868', roughness: 0.9 });

      const pedDirt = new THREE.Mesh(new THREE.BoxGeometry(22, 4.5, 22), dirtMat);
      pedDirt.position.set(0, -19.25, 0);
      const pedTop = new THREE.Mesh(new THREE.BoxGeometry(22.4, 1.5, 22.4), topMat);
      pedTop.position.set(0, -16.75, 0);
      const stepStone = new THREE.Mesh(new THREE.BoxGeometry(26, 2, 26), stoneMat);
      stepStone.position.set(0, -22, 0);
      props.add(pedDirt, pedTop, stepStone);

      // Decorative voxel oak tree & lantern behind pedestal when backdrop is visible
      if (!transparentBackground) {
        const trunkMat = new THREE.MeshStandardMaterial({ color: '#6B4427', roughness: 0.9 });
        const leafMat = new THREE.MeshStandardMaterial({ color: pal.leaf, roughness: 0.85 });
        const lanternMat = new THREE.MeshStandardMaterial({
          color: '#EBC33F',
          emissive: '#EBC33F',
          emissiveIntensity: 0.65,
        });

        const trunk = new THREE.Mesh(new THREE.BoxGeometry(3.2, 14, 3.2), trunkMat);
        trunk.position.set(-16, -9, -14);
        const leaves = new THREE.Mesh(new THREE.BoxGeometry(10, 9, 10), leafMat);
        leaves.position.set(-16, 1, -14);
        const lantern = new THREE.Mesh(new THREE.BoxGeometry(2.2, 2.8, 2.2), lanternMat);
        lantern.position.set(9.5, -14.6, 8);
        props.add(trunk, leaves, lantern);
      }
    }
  }, [biome, showPedestal, transparentBackground]);

  useEffect(() => {
    if (viewerRef.current) {
      viewerRef.current.renderPaused = paused;
    }
  }, [paused]);

  return (
    <div ref={containerRef} className={`relative overflow-hidden ${className}`} onClick={onClick}>
      <canvas ref={canvasRef} className="block w-full h-full mc-pixelated" />
    </div>
  );
};
