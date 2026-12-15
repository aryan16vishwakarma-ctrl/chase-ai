import React, { useRef, useMemo } from 'react';
import { useFrame } from '@react-three/fiber';
import * as THREE from 'three';
import { CharacterConfig, AssistantState, TransformationForm } from '../types';

interface AnimeCharacterProps {
  config: CharacterConfig;
  state?: AssistantState;
  isInteractive?: boolean;
}

export const AnimeCharacter: React.FC<AnimeCharacterProps> = ({
  config,
  state = 'idle',
}) => {
  const rootRef = useRef<THREE.Group>(null);
  const headRef = useRef<THREE.Group>(null);
  const hairGroupRef = useRef<THREE.Group>(null);
  const torsoRef = useRef<THREE.Group>(null);
  const leftArmRef = useRef<THREE.Group>(null);
  const rightArmRef = useRef<THREE.Group>(null);
  const leftLegRef = useRef<THREE.Group>(null);
  const rightLegRef = useRef<THREE.Group>(null);
  const leftEyelidRef = useRef<THREE.Mesh>(null);
  const rightEyelidRef = useRef<THREE.Mesh>(null);
  const mouthRef = useRef<THREE.Mesh>(null);
  const sashRibbonRef = useRef<THREE.Group>(null);
  const auraRef = useRef<THREE.Mesh>(null);
  const auraInnerRef = useRef<THREE.Mesh>(null);
  const lightningGroupRef = useRef<THREE.Group>(null);

  const { body, face, hair, clothing, effects, transformation = 'base' } = config;

  // Memoized materials & colors
  const skinMat = useMemo(() => new THREE.MeshStandardMaterial({
    color: new THREE.Color(body.skinTone),
    roughness: 0.5,
    metalness: 0.05,
  }), [body.skinTone]);

  const hairMat = useMemo(() => {
    const isTransformed = transformation !== 'base';
    const isGlow = hair.glow || isTransformed;
    const baseCol = new THREE.Color(hair.color);
    return new THREE.MeshStandardMaterial({
      color: baseCol,
      emissive: isGlow ? baseCol : new THREE.Color(0x000000),
      emissiveIntensity: isGlow ? (hair.auraIntensity || 0.8) : 0.0,
      roughness: hair.metallic ? 0.2 : 0.45,
      metalness: hair.metallic ? 0.6 : 0.1,
    });
  }, [hair.color, hair.glow, hair.metallic, hair.auraIntensity, transformation]);

  const eyeMat = useMemo(() => new THREE.MeshStandardMaterial({
    color: new THREE.Color(face.eyeColor),
    emissive: face.eyeGlow ? new THREE.Color(face.eyeColor) : new THREE.Color(0x000000),
    emissiveIntensity: face.eyeGlow ? 0.9 : 0.0,
    roughness: 0.1,
  }), [face.eyeColor, face.eyeGlow]);

  const giPrimaryMat = useMemo(() => new THREE.MeshStandardMaterial({
    color: new THREE.Color(clothing.primaryColor || '#ea580c'),
    roughness: 0.65,
  }), [clothing.primaryColor]);

  const giSecondaryMat = useMemo(() => new THREE.MeshStandardMaterial({
    color: new THREE.Color(clothing.secondaryColor || '#1e3a8a'),
    roughness: 0.6,
  }), [clothing.secondaryColor]);

  const sashMat = useMemo(() => new THREE.MeshStandardMaterial({
    color: new THREE.Color(clothing.sashColor || clothing.secondaryColor || '#1e3a8a'),
    roughness: 0.55,
  }), [clothing.sashColor, clothing.secondaryColor]);

  const wristbandMat = useMemo(() => new THREE.MeshStandardMaterial({
    color: new THREE.Color(clothing.wristbandColor || clothing.secondaryColor || '#1e3a8a'),
    roughness: 0.5,
  }), [clothing.wristbandColor, clothing.secondaryColor]);

  const bootMat = useMemo(() => new THREE.MeshStandardMaterial({
    color: new THREE.Color(clothing.bootColor || clothing.secondaryColor || '#1e3a8a'),
    roughness: 0.45,
  }), [clothing.bootColor, clothing.secondaryColor]);

  const bootSoleMat = useMemo(() => new THREE.MeshStandardMaterial({
    color: new THREE.Color('#334155'),
    roughness: 0.7,
  }), []);

  // Aura Color & Intensity
  const auraColorHex = useMemo(() => {
    if (effects.auraColor) return effects.auraColor;
    if (effects.aura === 'golden') return '#eab308';
    if (effects.aura === 'blue') return '#06b6d4';
    if (effects.aura === 'crimson') return '#f43f5e';
    if (effects.aura === 'silver') return '#e2e8f0';
    return '#facc15';
  }, [effects.aura, effects.auraColor]);

  const hasAura = effects.aura !== 'none' || transformation !== 'base';

  // Hair Spikes Geometry generation
  const hairSpikes = useMemo(() => {
    const spikes: Array<{ pos: [number, number, number]; rot: [number, number, number]; scale: [number, number, number] }> = [];
    const style = hair.style || 'classic_spiky';

    if (style === 'upright_spikes' || transformation === 'golden' || transformation === 'blue') {
      // Powerful vertical surging spikes (Super Saiyan style)
      spikes.push(
        // Top crown tall spikes
        { pos: [0, 0.65, 0], rot: [0.1, 0, 0], scale: [0.45, 1.1, 0.45] },
        { pos: [-0.25, 0.6, 0.05], rot: [-0.05, 0, 0.28], scale: [0.4, 0.95, 0.4] },
        { pos: [0.25, 0.6, 0.05], rot: [-0.05, 0, -0.28], scale: [0.4, 0.95, 0.4] },
        { pos: [-0.45, 0.45, -0.05], rot: [-0.15, 0, 0.5], scale: [0.38, 0.85, 0.38] },
        { pos: [0.45, 0.45, -0.05], rot: [-0.15, 0, -0.5], scale: [0.38, 0.85, 0.38] },
        // Front bangs
        { pos: [-0.18, 0.25, 0.45], rot: [0.35, 0.1, 0.15], scale: [0.28, 0.6, 0.28] },
        { pos: [0.18, 0.25, 0.45], rot: [0.35, -0.1, -0.15], scale: [0.28, 0.6, 0.28] },
        { pos: [0, 0.35, 0.48], rot: [0.45, 0, 0], scale: [0.3, 0.7, 0.3] },
        // Back spikes
        { pos: [0, 0.4, -0.4], rot: [-0.5, 0, 0], scale: [0.4, 0.85, 0.4] },
        { pos: [-0.3, 0.3, -0.35], rot: [-0.4, 0, 0.4], scale: [0.35, 0.75, 0.35] },
        { pos: [0.3, 0.3, -0.35], rot: [-0.4, 0, -0.4], scale: [0.35, 0.75, 0.35] }
      );
    } else if (style === 'wild_messy' || transformation === 'crimson' || transformation === 'silver') {
      // Explosive, wild spiky hair
      spikes.push(
        { pos: [0, 0.6, -0.05], rot: [0.15, 0.2, 0], scale: [0.48, 1.05, 0.48] },
        { pos: [-0.35, 0.52, 0.1], rot: [0.1, 0.1, 0.4], scale: [0.42, 0.95, 0.42] },
        { pos: [0.35, 0.52, 0.1], rot: [0.1, -0.1, -0.4], scale: [0.42, 0.95, 0.42] },
        { pos: [-0.55, 0.35, 0], rot: [0, 0.2, 0.65], scale: [0.4, 0.85, 0.4] },
        { pos: [0.55, 0.35, 0], rot: [0, -0.2, -0.65], scale: [0.4, 0.85, 0.4] },
        { pos: [-0.22, 0.2, 0.48], rot: [0.45, 0.2, 0.2], scale: [0.3, 0.65, 0.3] },
        { pos: [0.22, 0.2, 0.48], rot: [0.45, -0.2, -0.2], scale: [0.3, 0.65, 0.3] },
        { pos: [-0.05, 0.15, 0.52], rot: [0.55, 0.05, 0], scale: [0.26, 0.55, 0.26] },
        { pos: [0, 0.3, -0.48], rot: [-0.65, 0, 0], scale: [0.45, 0.9, 0.45] }
      );
    } else if (style === 'short_spiky') {
      spikes.push(
        { pos: [0, 0.48, 0], rot: [0.1, 0, 0], scale: [0.4, 0.75, 0.4] },
        { pos: [-0.25, 0.42, 0.05], rot: [0, 0, 0.3], scale: [0.35, 0.65, 0.35] },
        { pos: [0.25, 0.42, 0.05], rot: [0, 0, -0.3], scale: [0.35, 0.65, 0.35] },
        { pos: [-0.15, 0.22, 0.42], rot: [0.4, 0, 0.15], scale: [0.28, 0.5, 0.28] },
        { pos: [0.15, 0.22, 0.42], rot: [0.4, 0, -0.15], scale: [0.28, 0.5, 0.28] }
      );
    } else if (style === 'long_spiky') {
      spikes.push(
        { pos: [0, 0.62, 0], rot: [0.1, 0, 0], scale: [0.45, 1.1, 0.45] },
        { pos: [-0.3, 0.55, 0.05], rot: [0, 0, 0.35], scale: [0.4, 1.0, 0.4] },
        { pos: [0.3, 0.55, 0.05], rot: [0, 0, -0.35], scale: [0.4, 1.0, 0.4] },
        // Flowing side bangs extending down
        { pos: [-0.48, 0.05, 0.2], rot: [0.1, 0, 0.1], scale: [0.32, 0.95, 0.32] },
        { pos: [0.48, 0.05, 0.2], rot: [0.1, 0, -0.1], scale: [0.32, 0.95, 0.32] },
        { pos: [0, 0.1, -0.45], rot: [-0.4, 0, 0], scale: [0.45, 1.1, 0.45] }
      );
    } else if (style === 'backward_spikes') {
      spikes.push(
        { pos: [0, 0.55, -0.15], rot: [-0.4, 0, 0], scale: [0.45, 0.95, 0.45] },
        { pos: [-0.28, 0.48, -0.1], rot: [-0.35, 0, 0.3], scale: [0.4, 0.88, 0.4] },
        { pos: [0.28, 0.48, -0.1], rot: [-0.35, 0, -0.3], scale: [0.4, 0.88, 0.4] },
        { pos: [0, 0.32, 0.45], rot: [0.35, 0, 0], scale: [0.3, 0.6, 0.3] }
      );
    } else if (style === 'smooth') {
      spikes.push(
        // Sleek curved layered hair
        { pos: [0, 0.42, 0.02], rot: [0.05, 0, 0], scale: [0.42, 0.65, 0.42] },
        { pos: [-0.22, 0.35, 0.08], rot: [0.1, 0, 0.22], scale: [0.36, 0.58, 0.36] },
        { pos: [0.22, 0.35, 0.08], rot: [0.1, 0, -0.22], scale: [0.36, 0.58, 0.36] },
        { pos: [-0.35, 0.18, 0.25], rot: [0.25, 0, 0.15], scale: [0.28, 0.52, 0.28] },
        { pos: [0.35, 0.18, 0.25], rot: [0.25, 0, -0.15], scale: [0.28, 0.52, 0.28] },
        { pos: [0, 0.28, -0.3], rot: [-0.35, 0, 0], scale: [0.38, 0.68, 0.38] }
      );
    } else {
      // Classic Spiky (Default Goku Silhouette)
      spikes.push(
        // Center tall spike
        { pos: [0, 0.58, 0], rot: [0.12, 0, 0], scale: [0.45, 0.95, 0.45] },
        // Left & Right Crown Spikes
        { pos: [-0.3, 0.5, 0.05], rot: [-0.05, 0, 0.32], scale: [0.4, 0.88, 0.4] },
        { pos: [0.3, 0.5, 0.05], rot: [-0.05, 0, -0.32], scale: [0.4, 0.88, 0.4] },
        // Side sweep spikes
        { pos: [-0.5, 0.36, -0.05], rot: [-0.1, 0, 0.55], scale: [0.36, 0.8, 0.36] },
        { pos: [0.5, 0.36, -0.05], rot: [-0.1, 0, -0.55], scale: [0.36, 0.8, 0.36] },
        // Distinctive anime front forehead bangs
        { pos: [-0.18, 0.22, 0.44], rot: [0.42, 0.1, 0.15], scale: [0.28, 0.58, 0.28] },
        { pos: [0.18, 0.22, 0.44], rot: [0.42, -0.1, -0.15], scale: [0.28, 0.58, 0.28] },
        { pos: [0, 0.3, 0.46], rot: [0.48, 0, 0], scale: [0.28, 0.62, 0.28] },
        // Back mane
        { pos: [0, 0.35, -0.38], rot: [-0.55, 0, 0], scale: [0.42, 0.85, 0.42] },
        { pos: [-0.25, 0.25, -0.35], rot: [-0.45, 0, 0.35], scale: [0.35, 0.75, 0.35] },
        { pos: [0.25, 0.25, -0.35], rot: [-0.45, 0, -0.35], scale: [0.35, 0.75, 0.35] }
      );
    }
    return spikes;
  }, [hair.style, transformation]);

  // Animation frame loop
  useFrame((clockState) => {
    const t = clockState.clock.elapsedTime;

    // 1. Natural Blinking & Expression
    const blinkCycle = t % 4.2;
    const isBlinking = blinkCycle > 4.0 && blinkCycle < 4.15;
    if (leftEyelidRef.current && rightEyelidRef.current) {
      const eyelidScale = isBlinking || state === 'sleeping' ? 1.0 : 0.001;
      leftEyelidRef.current.scale.y = eyelidScale;
      rightEyelidRef.current.scale.y = eyelidScale;
    }

    // 2. Animated Talking Mouth
    if (mouthRef.current) {
      if (state === 'speaking') {
        const mouthOpen = Math.abs(Math.sin(t * 13)) * 0.85 + 0.15;
        mouthRef.current.scale.y = mouthOpen;
      } else if (state === 'powerup') {
        // Roaring open mouth during powerup
        mouthRef.current.scale.y = 1.3;
      } else {
        mouthRef.current.scale.y = 0.25;
      }
    }

    // 3. Flowing Sash Ribbons
    if (sashRibbonRef.current) {
      sashRibbonRef.current.rotation.z = Math.sin(t * 3.5) * 0.12;
      sashRibbonRef.current.rotation.x = Math.cos(t * 2.8) * 0.08;
    }

    // 4. Pulsing Dynamic Aura
    if (auraRef.current && hasAura) {
      const pulse = 1.0 + Math.sin(t * 9) * 0.08;
      auraRef.current.scale.set(pulse, pulse * 1.05, pulse);
      if (auraInnerRef.current) {
        const pulseInner = 1.0 + Math.cos(t * 12) * 0.05;
        auraInnerRef.current.scale.set(pulseInner, pulseInner * 1.03, pulseInner);
      }
    }

    // 5. Electric Lightning Arc Rotation
    if (lightningGroupRef.current) {
      lightningGroupRef.current.rotation.y = t * 4;
      lightningGroupRef.current.visible = Boolean(effects.lightning || transformation === 'golden' || transformation === 'blue' || transformation === 'silver');
    }

    // 6. Character Rigging & State Animations
    if (rootRef.current && headRef.current && leftArmRef.current && rightArmRef.current && leftLegRef.current && rightLegRef.current) {
      // Base breathing
      const breath = Math.sin(t * 2.6) * 0.025;
      rootRef.current.position.y = breath;

      if (state === 'idle') {
        headRef.current.rotation.y = Math.sin(t * 0.75) * 0.12;
        headRef.current.rotation.x = Math.sin(t * 1.1) * 0.04;
        headRef.current.rotation.z = 0;
        leftArmRef.current.rotation.x = Math.sin(t * 2) * 0.06;
        rightArmRef.current.rotation.x = -Math.sin(t * 2) * 0.06;
        leftArmRef.current.rotation.z = 0.14;
        rightArmRef.current.rotation.z = -0.14;
        leftLegRef.current.rotation.x = 0;
        rightLegRef.current.rotation.x = 0;
      } else if (state === 'walking') {
        const walkCycle = t * 7;
        const swing = Math.sin(walkCycle) * 0.55;
        leftArmRef.current.rotation.x = swing;
        rightArmRef.current.rotation.x = -swing;
        leftArmRef.current.rotation.z = 0.12;
        rightArmRef.current.rotation.z = -0.12;
        leftLegRef.current.rotation.x = -swing * 0.85;
        rightLegRef.current.rotation.x = swing * 0.85;
        rootRef.current.position.y = Math.abs(Math.sin(walkCycle * 2)) * 0.06;
      } else if (state === 'running') {
        const runCycle = t * 11;
        const swing = Math.sin(runCycle) * 0.85;
        rootRef.current.rotation.x = 0.25; // Forward athletic lean
        leftArmRef.current.rotation.x = swing * 1.1;
        rightArmRef.current.rotation.x = -swing * 1.1;
        leftLegRef.current.rotation.x = -swing;
        rightLegRef.current.rotation.x = swing;
        rootRef.current.position.y = Math.abs(Math.sin(runCycle * 2)) * 0.12;
      } else if (state === 'powerup') {
        // Saiyan Power-Up Stance: Clenched fists, crouching, head back
        rootRef.current.position.y = -0.1 + (Math.random() - 0.5) * 0.04; // Energy tremor
        headRef.current.rotation.x = -0.35;
        headRef.current.rotation.y = (Math.random() - 0.5) * 0.05;
        leftArmRef.current.rotation.x = -0.6;
        rightArmRef.current.rotation.x = -0.6;
        leftArmRef.current.rotation.z = 0.5;
        rightArmRef.current.rotation.z = -0.5;
        leftLegRef.current.rotation.x = -0.2;
        rightLegRef.current.rotation.x = 0.2;
      } else if (state === 'victory' || state === 'celebrating') {
        // High Victory Fist Pump
        rootRef.current.position.y = Math.abs(Math.sin(t * 6)) * 0.25;
        rightArmRef.current.rotation.x = -2.9;
        rightArmRef.current.rotation.z = -0.2;
        leftArmRef.current.rotation.x = -0.5;
        leftArmRef.current.rotation.z = 0.4;
        headRef.current.rotation.x = -0.15;
      } else if (state === 'speaking') {
        headRef.current.rotation.x = Math.sin(t * 7) * 0.06;
        headRef.current.rotation.y = Math.cos(t * 3.5) * 0.1;
        rightArmRef.current.rotation.x = Math.sin(t * 5) * 0.25 - 0.4;
        leftArmRef.current.rotation.x = -Math.cos(t * 5) * 0.18;
      } else if (state === 'listening') {
        headRef.current.rotation.z = 0.16;
        headRef.current.rotation.y = 0.12;
        leftArmRef.current.rotation.x = 0.05;
        rightArmRef.current.rotation.x = 0.05;
        leftArmRef.current.rotation.z = 0.15;
        rightArmRef.current.rotation.z = -0.15;
      } else if (state === 'thinking') {
        headRef.current.rotation.x = -0.22;
        headRef.current.rotation.y = -0.18;
        rightArmRef.current.rotation.x = -2.1;
        rightArmRef.current.rotation.y = -0.35;
        rightArmRef.current.rotation.z = -0.45;
        leftArmRef.current.rotation.x = 0.1;
      } else if (state === 'greeting') {
        headRef.current.rotation.y = 0.1;
        rightArmRef.current.rotation.x = -2.4;
        rightArmRef.current.rotation.z = Math.sin(t * 9) * 0.35 - 0.2;
        leftArmRef.current.rotation.x = 0.05;
      } else if (state === 'sleeping') {
        headRef.current.rotation.x = 0.45;
        rootRef.current.position.y = -0.08 + Math.sin(t * 1.2) * 0.02;
        leftArmRef.current.rotation.x = 0.25;
        rightArmRef.current.rotation.x = 0.25;
      } else if (state === 'jumping') {
        const jumpPhase = Math.sin(t * 8);
        rootRef.current.position.y = 0.35 + jumpPhase * 0.15;
        leftArmRef.current.rotation.x = -1.5;
        rightArmRef.current.rotation.x = -1.5;
        leftLegRef.current.rotation.x = 0.4;
        rightLegRef.current.rotation.x = -0.3;
      } else if (state === 'landing') {
        rootRef.current.position.y = -0.15;
        leftLegRef.current.rotation.x = -0.4;
        rightLegRef.current.rotation.x = -0.4;
        leftArmRef.current.rotation.z = 0.4;
        rightArmRef.current.rotation.z = -0.4;
      } else if (state === 'turning') {
        headRef.current.rotation.y = Math.sin(t * 5) * 0.4;
        rootRef.current.rotation.y += 0.05;
      }
    }
  });

  const muscleScale = body.muscleDefinition || 1.15;
  const shoulderW = body.shoulderWidth || 1.15;

  return (
    <group ref={rootRef} scale={[body.bodyWidth, body.height, 1.0]}>
      {/* ========================================================
          1. ENERGY AURA & KI EFFECTS
      ======================================================== */}
      {hasAura && (
        <group position={[0, 1.1, 0]}>
          {/* Outer Flame Aura Mesh */}
          <mesh ref={auraRef}>
            <cylinderGeometry args={[0.9, 1.3, 2.7, 16, 1, true]} />
            <meshBasicMaterial
              color={new THREE.Color(auraColorHex)}
              transparent
              opacity={0.32}
              side={THREE.DoubleSide}
              blending={THREE.AdditiveBlending}
              depthWrite={false}
            />
          </mesh>

          {/* Inner Radiant Core Aura */}
          <mesh ref={auraInnerRef}>
            <cylinderGeometry args={[0.65, 0.95, 2.5, 12, 1, true]} />
            <meshBasicMaterial
              color={new THREE.Color(auraColorHex)}
              transparent
              opacity={0.5}
              side={THREE.DoubleSide}
              blending={THREE.AdditiveBlending}
              depthWrite={false}
            />
          </mesh>

          {/* Ground Energy Radiance Ring */}
          <mesh position={[0, -1.3, 0]} rotation={[-Math.PI / 2, 0, 0]}>
            <ringGeometry args={[0.4, 1.3, 24]} />
            <meshBasicMaterial
              color={new THREE.Color(auraColorHex)}
              transparent
              opacity={0.4}
              side={THREE.DoubleSide}
              blending={THREE.AdditiveBlending}
              depthWrite={false}
            />
          </mesh>

          {/* Electric Lightning Arcs */}
          <group ref={lightningGroupRef}>
            {[0, 1.2, 2.4, 3.6, 4.8].map((angle, idx) => (
              <mesh
                key={idx}
                position={[Math.cos(angle) * 0.85, (idx - 2) * 0.45, Math.sin(angle) * 0.85]}
                rotation={[idx * 0.3, idx * 0.8, idx * 0.4]}
              >
                <boxGeometry args={[0.04, 0.35, 0.04]} />
                <meshBasicMaterial
                  color={new THREE.Color('#ffffff')}
                  blending={THREE.AdditiveBlending}
                />
              </mesh>
            ))}
          </group>
        </group>
      )}

      {/* ========================================================
          2. ANIME HEAD & EXPRESSIVE FACE
      ======================================================== */}
      <group ref={headRef} position={[0, 1.95, 0]}>
        {/* Head Base - Smooth Anime Chin & Cranium */}
        <mesh position={[0, 0, 0]} material={skinMat} castShadow>
          <sphereGeometry args={[0.45, 20, 20]} />
        </mesh>
        {/* Tapered Anime Jaw / Chin */}
        <mesh position={[0, -0.22, 0.08]} rotation={[0.2, 0, 0]} material={skinMat}>
          <coneGeometry args={[0.3, 0.42, 16]} />
        </mesh>

        {/* Anime Ears */}
        <mesh position={[-0.44, -0.05, -0.02]} rotation={[0, -0.3, 0]} material={skinMat}>
          <capsuleGeometry args={[0.07, 0.16, 6, 8]} />
        </mesh>
        <mesh position={[0.44, -0.05, -0.02]} rotation={[0, 0.3, 0]} material={skinMat}>
          <capsuleGeometry args={[0.07, 0.16, 6, 8]} />
        </mesh>

        {/* Small Anime Nose */}
        <mesh position={[0, -0.08, 0.43]} rotation={[0.4, 0, 0]} material={skinMat}>
          <coneGeometry args={[0.04, 0.09, 8]} />
        </mesh>

        {/* Expressive Anime Mouth */}
        <mesh ref={mouthRef} position={[0, -0.22, 0.38]}>
          <boxGeometry args={[0.16, 0.05, 0.04]} />
          <meshBasicMaterial color="#78350f" />
        </mesh>

        {/* Anime Eyes Left & Right */}
        {[-1, 1].map((side) => (
          <group key={side} position={[side * 0.18, 0.02, 0.36]}>
            {/* White Sclera Base */}
            <mesh scale={[1.1, 0.85, 0.2]}>
              <sphereGeometry args={[0.1, 12, 12]} />
              <meshBasicMaterial color="#ffffff" />
            </mesh>
            {/* Iris */}
            <mesh position={[0, 0, 0.02]} scale={[0.85, 0.85, 0.15]} material={eyeMat}>
              <sphereGeometry args={[0.08, 12, 12]} />
            </mesh>
            {/* Pupil */}
            <mesh position={[0, 0, 0.03]} scale={[0.45, 0.45, 0.1]}>
              <sphereGeometry args={[0.06, 8, 8]} />
              <meshBasicMaterial color="#000000" />
            </mesh>
            {/* Signature Anime Eye Highlight Glint */}
            <mesh position={[0.03, 0.03, 0.04]}>
              <sphereGeometry args={[0.022, 6, 6]} />
              <meshBasicMaterial color="#ffffff" />
            </mesh>
            <mesh position={[-0.02, -0.02, 0.04]}>
              <sphereGeometry args={[0.012, 6, 6]} />
              <meshBasicMaterial color="#ffffff" />
            </mesh>

            {/* Eyelid (Blinking) */}
            <mesh
              ref={side === -1 ? leftEyelidRef : rightEyelidRef}
              position={[0, 0.05, 0.045]}
              material={skinMat}
            >
              <boxGeometry args={[0.22, 0.14, 0.06]} />
            </mesh>

            {/* Sharp Anime Eyebrow */}
            <mesh
              position={[0, 0.12, 0.04]}
              rotation={[0, 0, side * (face.eyebrows === 'fierce' ? -0.28 : -0.15)]}
            >
              <boxGeometry args={[0.22, 0.035, 0.04]} />
              <meshStandardMaterial color={hairMat.color} />
            </mesh>
          </group>
        ))}

        {/* ========================================================
            3. MODULAR 3D SPIKY ANIME HAIR
        ======================================================== */}
        <group ref={hairGroupRef} position={[0, 0.15, 0]}>
          {hairSpikes.map((spike, idx) => (
            <mesh
              key={idx}
              position={spike.pos}
              rotation={spike.rot}
              scale={[spike.scale[0], spike.scale[1] * hair.length, spike.scale[2]]}
              material={hairMat}
              castShadow
            >
              <coneGeometry args={[0.4, 0.9, 5]} />
            </mesh>
          ))}
        </group>
      </group>

      {/* ========================================================
          4. ATHLETIC TORSO & MARTIAL ARTS GI OUTFIT
      ======================================================== */}
      <group ref={torsoRef} position={[0, 1.25, 0]} scale={[shoulderW, 1.0, 1.0]}>
        {/* Navy Base Undershirt (Chest & Shoulders) */}
        <mesh position={[0, 0.22, 0]} material={giSecondaryMat} castShadow>
          <capsuleGeometry args={[0.34 * muscleScale, 0.35, 8, 12]} />
        </mesh>

        {/* Orange Outer Martial Arts Gi Vest */}
        <mesh position={[0, 0.12, 0]} material={giPrimaryMat} castShadow>
          <cylinderGeometry args={[0.38 * muscleScale, 0.32, 0.6, 12]} />
        </mesh>

        {/* V-Neck Cutout Opening displaying Undershirt */}
        <mesh position={[0, 0.32, 0.18]} rotation={[0.4, 0, 0]} material={giSecondaryMat}>
          <boxGeometry args={[0.2, 0.25, 0.15]} />
        </mesh>

        {/* Muscular Neck */}
        <mesh position={[0, 0.48, 0]} material={skinMat}>
          <cylinderGeometry args={[0.18 * muscleScale, 0.22 * muscleScale, 0.2, 12]} />
        </mesh>

        {/* Tied Martial Arts Sash Belt */}
        <mesh position={[0, -0.22, 0]} material={sashMat} castShadow>
          <cylinderGeometry args={[0.34, 0.34, 0.12, 16]} />
        </mesh>

        {/* Sash Knot with Flowing Ribbon Ribbons */}
        <group ref={sashRibbonRef} position={[0.18, -0.26, 0.3]}>
          <mesh material={sashMat}>
            <sphereGeometry args={[0.07, 8, 8]} />
          </mesh>
          <mesh position={[0.05, -0.16, 0.02]} rotation={[0.2, 0, -0.2]} material={sashMat}>
            <boxGeometry args={[0.08, 0.28, 0.03]} />
          </mesh>
          <mesh position={[-0.04, -0.18, 0.02]} rotation={[0.15, 0, 0.1]} material={sashMat}>
            <boxGeometry args={[0.08, 0.32, 0.03]} />
          </mesh>
        </group>
      </group>

      {/* ========================================================
          5. MUSCULAR ARMS & MARTIAL ARTS WRISTBANDS
      ======================================================== */}
      {/* Left Arm */}
      <group ref={leftArmRef} position={[-0.45 * shoulderW, 1.55, 0]}>
        {/* Shoulder / Deltoid */}
        <mesh position={[0, -0.05, 0]} material={skinMat}>
          <sphereGeometry args={[0.17 * muscleScale, 10, 10]} />
        </mesh>
        {/* Bicep Upper Arm */}
        <mesh position={[0, -0.28, 0]} material={skinMat} castShadow>
          <capsuleGeometry args={[0.13 * muscleScale, 0.24, 8, 10]} />
        </mesh>
        {/* Forearm */}
        <mesh position={[0, -0.58, 0]} material={skinMat}>
          <capsuleGeometry args={[0.12 * muscleScale, 0.24, 8, 10]} />
        </mesh>
        {/* Martial Arts Wristband (Navy Blue) */}
        <mesh position={[0, -0.68, 0]} material={wristbandMat} castShadow>
          <cylinderGeometry args={[0.14 * muscleScale, 0.14 * muscleScale, 0.14, 12]} />
        </mesh>
        {/* Anime Hand */}
        <mesh position={[0, -0.84, 0]} material={skinMat}>
          <sphereGeometry args={[0.11, 8, 8]} />
        </mesh>
      </group>

      {/* Right Arm */}
      <group ref={rightArmRef} position={[0.45 * shoulderW, 1.55, 0]}>
        <mesh position={[0, -0.05, 0]} material={skinMat}>
          <sphereGeometry args={[0.17 * muscleScale, 10, 10]} />
        </mesh>
        <mesh position={[0, -0.28, 0]} material={skinMat} castShadow>
          <capsuleGeometry args={[0.13 * muscleScale, 0.24, 8, 10]} />
        </mesh>
        <mesh position={[0, -0.58, 0]} material={skinMat}>
          <capsuleGeometry args={[0.12 * muscleScale, 0.24, 8, 10]} />
        </mesh>
        <mesh position={[0, -0.68, 0]} material={wristbandMat} castShadow>
          <cylinderGeometry args={[0.14 * muscleScale, 0.14 * muscleScale, 0.14, 12]} />
        </mesh>
        <mesh position={[0, -0.84, 0]} material={skinMat}>
          <sphereGeometry args={[0.11, 8, 8]} />
        </mesh>
      </group>

      {/* ========================================================
          6. GI TROUSERS & COMBAT BOOTS
      ======================================================== */}
      {/* Left Leg */}
      <group ref={leftLegRef} position={[-0.22, 0.95, 0]}>
        {/* Upper Baggy Gi Pant Leg */}
        <mesh position={[0, -0.3, 0]} material={giPrimaryMat} castShadow>
          <capsuleGeometry args={[0.18, 0.38, 8, 10]} />
        </mesh>
        {/* Lower Leg Gi Trousers */}
        <mesh position={[0, -0.62, 0]} material={giPrimaryMat}>
          <capsuleGeometry args={[0.16, 0.32, 8, 10]} />
        </mesh>
        {/* Martial Arts Boot (Navy Blue with Ankle Wrap) */}
        <mesh position={[0, -0.88, 0.04]} material={bootMat} castShadow>
          <boxGeometry args={[0.22, 0.24, 0.32]} />
        </mesh>
        {/* Boot Sole */}
        <mesh position={[0, -1.02, 0.04]} material={bootSoleMat}>
          <boxGeometry args={[0.24, 0.06, 0.35]} />
        </mesh>
      </group>

      {/* Right Leg */}
      <group ref={rightLegRef} position={[0.22, 0.95, 0]}>
        <mesh position={[0, -0.3, 0]} material={giPrimaryMat} castShadow>
          <capsuleGeometry args={[0.18, 0.38, 8, 10]} />
        </mesh>
        <mesh position={[0, -0.62, 0]} material={giPrimaryMat}>
          <capsuleGeometry args={[0.16, 0.32, 8, 10]} />
        </mesh>
        <mesh position={[0, -0.88, 0.04]} material={bootMat} castShadow>
          <boxGeometry args={[0.22, 0.24, 0.32]} />
        </mesh>
        <mesh position={[0, -1.02, 0.04]} material={bootSoleMat}>
          <boxGeometry args={[0.24, 0.06, 0.35]} />
        </mesh>
      </group>
    </group>
  );
};

