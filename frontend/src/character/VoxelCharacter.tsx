import React, { useRef, useMemo } from 'react';
import { useFrame } from '@react-three/fiber';
import * as THREE from 'three';
import { CharacterConfig, AssistantState } from '../types';
import { ParticleEffect } from './ParticleEffect';

interface VoxelCharacterProps {
  config: CharacterConfig;
  state?: AssistantState;
  isInteractive?: boolean;
}

export const VoxelCharacter: React.FC<VoxelCharacterProps> = ({
  config,
  state = 'idle',
  isInteractive = true,
}) => {
  const rootRef = useRef<THREE.Group>(null);
  const headRef = useRef<THREE.Group>(null);
  const torsoRef = useRef<THREE.Group>(null);
  const leftArmRef = useRef<THREE.Group>(null);
  const rightArmRef = useRef<THREE.Group>(null);
  const leftLegRef = useRef<THREE.Group>(null);
  const rightLegRef = useRef<THREE.Group>(null);
  const mouthRef = useRef<THREE.Mesh>(null);
  const leftEyelidRef = useRef<THREE.Mesh>(null);
  const rightEyelidRef = useRef<THREE.Mesh>(null);
  const laptopRef = useRef<THREE.Group>(null);
  const questionMarkRef = useRef<THREE.Group>(null);
  const statusBadgeRef = useRef<THREE.Group>(null);

  // Extract config values
  const { body, face, hair, clothing, accessories, effects } = config;

  // Colors
  const skinColor = useMemo(() => new THREE.Color(body?.skinTone || '#ffcd94'), [body?.skinTone]);
  const eyeColor = useMemo(() => new THREE.Color(face?.eyeColor || '#00CFFF'), [face?.eyeColor]);
  const hairColor = useMemo(() => new THREE.Color(hair?.color || '#3d2314'), [hair?.color]);
  const primaryClothColor = useMemo(() => new THREE.Color(clothing?.primaryColor || '#18181b'), [clothing?.primaryColor]);
  const secondaryClothColor = useMemo(() => new THREE.Color(clothing?.secondaryColor || '#00CFFF'), [clothing?.secondaryColor]);
  const headphoneColor = useMemo(() => new THREE.Color(accessories?.headphonesColor || '#00CFFF'), [accessories?.headphonesColor]);
  const shoeColor = useMemo(() => new THREE.Color(clothing?.bootColor || '#00CFFF'), [clothing?.bootColor]);

  // Speed multiplier
  const speedMult = useMemo(() => {
    if (config.animationSpeed === 'slow') return 0.7;
    if (config.animationSpeed === 'fast') return 1.45;
    return 1.0;
  }, [config.animationSpeed]);

  const auraColor = useMemo(() => {
    if (effects?.aura === 'cyan') return '#00CFFF';
    if (effects?.aura === 'purple') return '#a855f7';
    if (effects?.aura === 'emerald') return '#10b981';
    if (effects?.aura === 'nether') return '#f97316';
    if (effects?.aura === 'golden') return '#facc15';
    return '#38bdf8';
  }, [effects?.aura]);

  // Animation frame loop
  useFrame((clockState, delta) => {
    const rawT = clockState.clock.elapsedTime * speedMult;
    const t = rawT;

    // 1. Blinking Logic
    const blinkCycle = t % 3.6;
    const isBlinking = blinkCycle > 3.4 && blinkCycle < 3.55;
    const isAsleep = state === 'sleeping';
    if (leftEyelidRef.current && rightEyelidRef.current) {
      leftEyelidRef.current.scale.y = isBlinking || isAsleep ? 1.0 : 0.001;
      rightEyelidRef.current.scale.y = isBlinking || isAsleep ? 1.0 : 0.001;
    }

    // 2. Talking / Mouth Logic
    if (mouthRef.current) {
      if (state === 'speaking') {
        const mouthOpen = Math.abs(Math.sin(t * 14)) * 0.85 + 0.15;
        mouthRef.current.scale.y = mouthOpen;
      } else {
        mouthRef.current.scale.y = 0.25;
      }
    }

    // 3. Floating Question Mark / Badges
    if (questionMarkRef.current) {
      questionMarkRef.current.position.y = 1.95 + Math.sin(t * 3) * 0.08;
      questionMarkRef.current.rotation.y = Math.sin(t * 2) * 0.3;
    }

    if (statusBadgeRef.current) {
      statusBadgeRef.current.position.y = 1.95 + Math.sin(t * 4) * 0.06;
    }

    // 4. Laptop Bobbing
    if (laptopRef.current) {
      if (state === 'sitting' || state === 'interacting') {
        laptopRef.current.position.y = -0.05 + Math.sin(t * 2) * 0.01;
      }
    }

    // 5. Limbs and Body State Machine
    if (
      rootRef.current &&
      headRef.current &&
      torsoRef.current &&
      leftArmRef.current &&
      rightArmRef.current &&
      leftLegRef.current &&
      rightLegRef.current
    ) {
      // Gentle breathing idle
      const breath = Math.sin(t * 2.4) * 0.025;
      rootRef.current.position.y = breath;
      torsoRef.current.position.y = 0.9;
      torsoRef.current.rotation.x = 0;
      torsoRef.current.rotation.y = 0;

      // Default limb resets
      leftArmRef.current.rotation.set(0, 0, 0.08);
      rightArmRef.current.rotation.set(0, 0, -0.08);
      leftLegRef.current.rotation.set(0, 0, 0);
      rightLegRef.current.rotation.set(0, 0, 0);
      leftLegRef.current.position.set(-0.18, 0.45, 0);
      rightLegRef.current.position.set(0.18, 0.45, 0);
      headRef.current.rotation.set(0, 0, 0);

      switch (state) {
        case 'idle': {
          // Dynamic Minecraft idle: breathing body bob + periodic head turn (look around)
          const lookCycle = (t * 0.4) % (Math.PI * 2);
          const isLooking = Math.sin(lookCycle) > 0.35;
          const lookAngle = isLooking ? Math.sin(lookCycle * 2) * 0.28 : 0;
          headRef.current.rotation.y = Math.sin(t * 0.8) * 0.08 + lookAngle;
          headRef.current.rotation.x = Math.sin(t * 1.2) * 0.04;
          leftArmRef.current.rotation.x = Math.sin(t * 2.0) * 0.06;
          rightArmRef.current.rotation.x = -Math.sin(t * 2.0) * 0.06;
          break;
        }

        case 'walking': {
          // Classic Minecraft walking swing: opposite arm & leg swings with vertical body bob
          const walkCycle = t * 6.5;
          const swing = Math.sin(walkCycle) * 0.65;
          leftArmRef.current.rotation.x = swing;
          rightArmRef.current.rotation.x = -swing;
          leftLegRef.current.rotation.x = -swing;
          rightLegRef.current.rotation.x = swing;
          rootRef.current.position.y = Math.abs(Math.sin(walkCycle)) * 0.06;
          headRef.current.rotation.y = Math.sin(walkCycle * 0.5) * 0.08;
          break;
        }

        case 'running': {
          // High-speed sprint: forward torso lean, wider strides, rapid arm drive
          const runCycle = t * 11;
          const swing = Math.sin(runCycle) * 1.1;
          torsoRef.current.rotation.x = 0.22;
          headRef.current.rotation.x = -0.15;
          leftArmRef.current.rotation.x = swing;
          rightArmRef.current.rotation.x = -swing;
          leftLegRef.current.rotation.x = -swing;
          rightLegRef.current.rotation.x = swing;
          rootRef.current.position.y = Math.abs(Math.sin(runCycle)) * 0.12;
          break;
        }

        case 'jumping': {
          // Authentic 4-Phase Minecraft Jump Cycle:
          // Phase 1: Crouch/Prep -> Phase 2: Launch -> Phase 3: Apex/Airborne -> Phase 4: Landing/Compression
          const jumpPhase = (t * 3.8) % (Math.PI * 2);
          if (jumpPhase < 0.8) {
            // Phase 1: Crouch Prep (compress down, knees bend)
            rootRef.current.position.y = -0.1;
            leftLegRef.current.rotation.x = 0.25;
            rightLegRef.current.rotation.x = 0.25;
            leftArmRef.current.rotation.x = 0.35;
            rightArmRef.current.rotation.x = 0.35;
          } else if (jumpPhase < 2.2) {
            // Phase 2: Launch / Upward Thrust
            const progress = (jumpPhase - 0.8) / 1.4;
            rootRef.current.position.y = Math.sin(progress * Math.PI * 0.5) * 0.48;
            leftArmRef.current.rotation.x = -1.4;
            rightArmRef.current.rotation.x = -1.4;
            leftLegRef.current.rotation.x = -0.3;
            rightLegRef.current.rotation.x = 0.3;
          } else if (jumpPhase < 4.2) {
            // Phase 3: Airborne / Apex Pose
            rootRef.current.position.y = 0.48 - Math.pow(jumpPhase - 3.2, 2) * 0.12;
            leftArmRef.current.rotation.x = -1.2;
            rightArmRef.current.rotation.x = -1.2;
            leftArmRef.current.rotation.z = 0.4;
            rightArmRef.current.rotation.z = -0.4;
            leftLegRef.current.rotation.x = -0.45;
            rightLegRef.current.rotation.x = 0.35;
          } else {
            // Phase 4: Landing Compression & Recovery
            const landProgress = (jumpPhase - 4.2) / (Math.PI * 2 - 4.2);
            rootRef.current.position.y = -0.12 * Math.sin(landProgress * Math.PI);
            leftLegRef.current.rotation.x = 0.2;
            rightLegRef.current.rotation.x = 0.2;
            leftArmRef.current.rotation.x = 0.2;
            rightArmRef.current.rotation.x = 0.2;
          }
          break;
        }

        case 'landing': {
          // Landing impact squish
          rootRef.current.position.y = -0.14;
          leftLegRef.current.rotation.x = 0.3;
          rightLegRef.current.rotation.x = 0.3;
          leftArmRef.current.rotation.x = 0.25;
          rightArmRef.current.rotation.x = 0.25;
          break;
        }

        case 'turning': {
          // Body turning with head leading rotation and feet shuffling
          const turnCycle = t * 4.5;
          headRef.current.rotation.y = Math.sin(turnCycle) * 0.42;
          torsoRef.current.rotation.y = Math.sin(turnCycle) * 0.22;
          rootRef.current.rotation.y = Math.sin(turnCycle * 0.5) * 0.5;
          leftLegRef.current.rotation.x = Math.sin(turnCycle * 2) * 0.28;
          rightLegRef.current.rotation.x = -Math.sin(turnCycle * 2) * 0.28;
          leftArmRef.current.rotation.x = -Math.sin(turnCycle * 2) * 0.22;
          rightArmRef.current.rotation.x = Math.sin(turnCycle * 2) * 0.22;
          break;
        }

        case 'sitting': {
          // Legs bent forward 90 degrees horizontally, sitting pose
          rootRef.current.position.y = -0.32;
          torsoRef.current.position.y = 0.82;
          leftLegRef.current.rotation.x = -Math.PI / 2;
          rightLegRef.current.rotation.x = -Math.PI / 2;
          leftLegRef.current.position.z = 0.28;
          rightLegRef.current.position.z = 0.28;
          // Typing hands on laptop
          leftArmRef.current.rotation.x = -1.1 + Math.sin(t * 10) * 0.08;
          leftArmRef.current.rotation.y = 0.25;
          rightArmRef.current.rotation.x = -1.1 + Math.cos(t * 10) * 0.08;
          rightArmRef.current.rotation.y = -0.25;
          headRef.current.rotation.x = 0.22;
          break;
        }

        case 'interacting': {
          // Focused working and typing
          rootRef.current.position.y = -0.32;
          leftLegRef.current.rotation.x = -Math.PI / 2;
          rightLegRef.current.rotation.x = -Math.PI / 2;
          leftLegRef.current.position.z = 0.28;
          rightLegRef.current.position.z = 0.28;
          leftArmRef.current.rotation.x = -1.15 + Math.sin(t * 14) * 0.12;
          rightArmRef.current.rotation.x = -1.15 + Math.cos(t * 14) * 0.12;
          headRef.current.rotation.x = 0.25 + Math.sin(t * 3) * 0.05;
          headRef.current.rotation.y = Math.sin(t * 1.5) * 0.1;
          break;
        }

        case 'speaking': {
          // Expressive talking with rhythmic head nodding & hand gestures
          headRef.current.rotation.x = Math.sin(t * 7) * 0.1;
          headRef.current.rotation.y = Math.cos(t * 3.5) * 0.15;
          rightArmRef.current.rotation.x = Math.sin(t * 5) * 0.35 - 0.55;
          rightArmRef.current.rotation.z = -0.25;
          leftArmRef.current.rotation.x = -Math.cos(t * 4.5) * 0.25 - 0.2;
          break;
        }

        case 'listening': {
          // Attentive listening posture, head cocked
          headRef.current.rotation.z = 0.16;
          headRef.current.rotation.y = 0.14;
          headRef.current.rotation.x = -0.06;
          leftArmRef.current.rotation.x = -0.25;
          rightArmRef.current.rotation.x = -0.25;
          leftArmRef.current.rotation.z = 0.15;
          rightArmRef.current.rotation.z = -0.15;
          break;
        }

        case 'thinking': {
          // Looking upward, right hand to chin
          headRef.current.rotation.x = -0.24;
          headRef.current.rotation.y = -0.22;
          headRef.current.rotation.z = 0.08;
          rightArmRef.current.rotation.x = -2.1;
          rightArmRef.current.rotation.y = -0.45;
          rightArmRef.current.rotation.z = -0.4;
          leftArmRef.current.rotation.x = 0.15;
          break;
        }

        case 'happy': {
          // Cheerful hopping with both arms waving high
          rootRef.current.position.y = Math.abs(Math.sin(t * 8)) * 0.28;
          headRef.current.rotation.x = -0.15;
          headRef.current.rotation.y = Math.sin(t * 6) * 0.12;
          rightArmRef.current.rotation.x = -2.6;
          rightArmRef.current.rotation.z = Math.sin(t * 8) * 0.3 - 0.3;
          leftArmRef.current.rotation.x = -2.6;
          leftArmRef.current.rotation.z = -Math.sin(t * 8) * 0.3 + 0.3;
          break;
        }

        case 'sleeping': {
          // Deep sleep, head drooping down, slow breath
          rootRef.current.position.y = -0.28;
          leftLegRef.current.rotation.x = -Math.PI / 2;
          rightLegRef.current.rotation.x = -Math.PI / 2;
          leftLegRef.current.position.z = 0.28;
          rightLegRef.current.position.z = 0.28;
          headRef.current.rotation.x = 0.42;
          headRef.current.rotation.z = 0.1;
          leftArmRef.current.rotation.x = 0.3;
          rightArmRef.current.rotation.x = 0.3;
          break;
        }

        case 'waking': {
          // Energetic morning stretch! Arms reaching high, eyes opening
          rootRef.current.position.y = Math.sin(t * 3) * 0.05;
          headRef.current.rotation.x = -0.2;
          rightArmRef.current.rotation.x = -2.8 + Math.sin(t * 4) * 0.2;
          rightArmRef.current.rotation.z = -0.35;
          leftArmRef.current.rotation.x = -2.8 + Math.sin(t * 4) * 0.2;
          leftArmRef.current.rotation.z = 0.35;
          break;
        }

        case 'success': {
          // Triumphant jump with arms up
          rootRef.current.position.y = Math.abs(Math.sin(t * 8)) * 0.38;
          rightArmRef.current.rotation.x = -2.7;
          leftArmRef.current.rotation.x = -2.7;
          rightArmRef.current.rotation.z = -0.4;
          leftArmRef.current.rotation.z = 0.4;
          headRef.current.rotation.x = -0.22;
          break;
        }

        case 'error': {
          // Confused head tilt and scratching head
          headRef.current.rotation.z = Math.sin(t * 4) * 0.24;
          headRef.current.rotation.y = Math.cos(t * 3) * 0.22;
          rightArmRef.current.rotation.x = -2.3;
          rightArmRef.current.rotation.y = -0.55;
          rightArmRef.current.rotation.z = -0.2;
          leftArmRef.current.rotation.x = 0.2;
          break;
        }

        case 'greeting': {
          // Friendly right arm wave
          headRef.current.rotation.y = 0.12;
          rightArmRef.current.rotation.x = -2.4;
          rightArmRef.current.rotation.z = Math.sin(t * 9) * 0.4 - 0.25;
          leftArmRef.current.rotation.x = 0.1;
          break;
        }

        default:
          break;
      }
    }
  });

  return (
    <group ref={rootRef} scale={[body?.bodyWidth || 1.0, body?.height || 1.0, 1.0]}>
      {/* --- AURA EFFECT --- */}
      {effects?.aura && effects.aura !== 'none' && (
        <mesh position={[0, 1.0, 0]}>
          <boxGeometry args={[1.65, 2.45, 1.25]} />
          <meshBasicMaterial
            color={auraColor}
            transparent
            opacity={Math.min(0.4, (effects?.glowIntensity || 1.0) * 0.25)}
            side={THREE.BackSide}
          />
        </mesh>
      )}

      {/* --- PARTICLES --- */}
      <ParticleEffect type={state === 'sleeping' ? 'zzz' : (effects?.particles || 'none')} />

      {/* --- FLOATING QUESTION MARK FOR THINKING --- */}
      {state === 'thinking' && (
        <group ref={questionMarkRef} position={[0.22, 1.95, 0.15]}>
          <mesh>
            <boxGeometry args={[0.2, 0.08, 0.08]} />
            <meshStandardMaterial color="#FFD700" emissive="#FFD700" emissiveIntensity={1.0} />
          </mesh>
          <mesh position={[0.06, -0.08, 0]}>
            <boxGeometry args={[0.08, 0.12, 0.08]} />
            <meshStandardMaterial color="#FFD700" emissive="#FFD700" emissiveIntensity={1.0} />
          </mesh>
          <mesh position={[0, -0.16, 0]}>
            <boxGeometry args={[0.1, 0.08, 0.08]} />
            <meshStandardMaterial color="#FFD700" emissive="#FFD700" emissiveIntensity={1.0} />
          </mesh>
          <mesh position={[0, -0.28, 0]}>
            <boxGeometry args={[0.08, 0.08, 0.08]} />
            <meshStandardMaterial color="#FFD700" emissive="#FFD700" emissiveIntensity={1.2} />
          </mesh>
        </group>
      )}

      {/* --- SUCCESS CHECKMARK --- */}
      {state === 'success' && (
        <group ref={statusBadgeRef} position={[0, 2.05, 0.2]}>
          <mesh position={[-0.08, -0.06, 0]} rotation={[0, 0, -0.785]}>
            <boxGeometry args={[0.14, 0.06, 0.06]} />
            <meshStandardMaterial color="#55FF55" emissive="#55FF55" emissiveIntensity={1.2} />
          </mesh>
          <mesh position={[0.08, 0.02, 0]} rotation={[0, 0, 0.785]}>
            <boxGeometry args={[0.26, 0.06, 0.06]} />
            <meshStandardMaterial color="#55FF55" emissive="#55FF55" emissiveIntensity={1.2} />
          </mesh>
        </group>
      )}

      {/* --- ERROR WARNING MARK --- */}
      {state === 'error' && (
        <group ref={statusBadgeRef} position={[0, 2.05, 0.2]}>
          <mesh position={[0, 0.06, 0]}>
            <boxGeometry args={[0.08, 0.24, 0.08]} />
            <meshStandardMaterial color="#FF5555" emissive="#FF5555" emissiveIntensity={1.4} />
          </mesh>
          <mesh position={[0, -0.14, 0]}>
            <boxGeometry args={[0.08, 0.08, 0.08]} />
            <meshStandardMaterial color="#FF5555" emissive="#FF5555" emissiveIntensity={1.4} />
          </mesh>
        </group>
      )}

      {/* --- LAPTOP PROP FOR SITTING / INTERACTING --- */}
      {(state === 'sitting' || state === 'interacting') && (
        <group ref={laptopRef} position={[0, 0.15, 0.42]}>
          {/* Laptop Base (Keyboard & Trackpad) */}
          <mesh castShadow position={[0, 0, 0]}>
            <boxGeometry args={[0.55, 0.04, 0.42]} />
            <meshStandardMaterial color="#27272a" roughness={0.6} />
          </mesh>
          {/* Glowing Keyboard Area */}
          <mesh position={[0, 0.025, 0.04]}>
            <boxGeometry args={[0.46, 0.01, 0.24]} />
            <meshStandardMaterial color="#09090b" roughness={0.4} />
          </mesh>
          {/* Trackpad */}
          <mesh position={[0, 0.025, -0.12]}>
            <boxGeometry args={[0.18, 0.01, 0.1]} />
            <meshStandardMaterial color="#3f3f46" roughness={0.5} />
          </mesh>
          {/* Laptop Screen Lid (tilted 110 degrees) */}
          <group position={[0, 0.02, 0.21]} rotation={[-0.45, 0, 0]}>
            {/* Screen Lid Back */}
            <mesh castShadow position={[0, 0.22, 0]}>
              <boxGeometry args={[0.55, 0.42, 0.03]} />
              <meshStandardMaterial color="#18181b" roughness={0.6} />
            </mesh>
            {/* Outer Lid Cyan "G" Logo */}
            <mesh position={[0, 0.22, 0.018]}>
              <boxGeometry args={[0.12, 0.12, 0.005]} />
              <meshStandardMaterial color="#00CFFF" emissive="#00CFFF" emissiveIntensity={0.8} />
            </mesh>
            {/* Inner Glowing Screen Display */}
            <mesh position={[0, 0.22, -0.018]}>
              <boxGeometry args={[0.48, 0.36, 0.005]} />
              <meshStandardMaterial
                color="#00CFFF"
                emissive="#00CFFF"
                emissiveIntensity={1.2}
                roughness={0.2}
              />
            </mesh>
            {/* Terminal Code Lines */}
            <mesh position={[-0.08, 0.28, -0.022]}>
              <boxGeometry args={[0.26, 0.02, 0.004]} />
              <meshBasicMaterial color="#ffffff" />
            </mesh>
            <mesh position={[-0.04, 0.23, -0.022]}>
              <boxGeometry args={[0.34, 0.02, 0.004]} />
              <meshBasicMaterial color="#ffffff" />
            </mesh>
            <mesh position={[-0.1, 0.18, -0.022]}>
              <boxGeometry args={[0.22, 0.02, 0.004]} />
              <meshBasicMaterial color="#ffffff" />
            </mesh>
          </group>
        </group>
      )}

      {/* ================= TORSO ================= */}
      <group ref={torsoRef} position={[0, 0.9, 0]}>
        {/* Torso Base Body */}
        <mesh castShadow receiveShadow>
          <boxGeometry args={[0.72, 0.92, 0.36]} />
          <meshStandardMaterial
            color={clothing?.outfit === 'armor' && clothing?.armor === 'diamond' ? '#00E5FF' : primaryClothColor}
            metalness={clothing?.outfit === 'armor' ? 0.6 : 0.05}
            roughness={clothing?.outfit === 'armor' ? 0.3 : 0.85}
          />
        </mesh>

        {/* --- SIGNATURE GOKU HOODIE DETAILS --- */}
        {/* Cyan Hoodie Drawstrings */}
        <mesh position={[-0.1, 0.15, 0.19]}>
          <boxGeometry args={[0.035, 0.32, 0.02]} />
          <meshStandardMaterial color={secondaryClothColor} emissive={secondaryClothColor} emissiveIntensity={0.3} />
        </mesh>
        <mesh position={[0.1, 0.15, 0.19]}>
          <boxGeometry args={[0.035, 0.32, 0.02]} />
          <meshStandardMaterial color={secondaryClothColor} emissive={secondaryClothColor} emissiveIntensity={0.3} />
        </mesh>

        {/* Bottom Waist Cyan Accent Band */}
        <mesh position={[0, -0.42, 0]}>
          <boxGeometry args={[0.74, 0.1, 0.38]} />
          <meshStandardMaterial color={secondaryClothColor} roughness={0.8} />
        </mesh>

        {/* Front Center Voxel "G" Logo */}
        <group position={[0, 0.04, 0.19]}>
          {/* Top Bar */}
          <mesh position={[0, 0.1, 0]}>
            <boxGeometry args={[0.18, 0.04, 0.015]} />
            <meshStandardMaterial color={secondaryClothColor} emissive={secondaryClothColor} emissiveIntensity={0.8} />
          </mesh>
          {/* Left Vertical Spine */}
          <mesh position={[-0.07, 0, 0]}>
            <boxGeometry args={[0.04, 0.24, 0.015]} />
            <meshStandardMaterial color={secondaryClothColor} emissive={secondaryClothColor} emissiveIntensity={0.8} />
          </mesh>
          {/* Bottom Bar */}
          <mesh position={[0, -0.1, 0]}>
            <boxGeometry args={[0.18, 0.04, 0.015]} />
            <meshStandardMaterial color={secondaryClothColor} emissive={secondaryClothColor} emissiveIntensity={0.8} />
          </mesh>
          {/* Right Lower Vertical Bar */}
          <mesh position={[0.07, -0.04, 0]}>
            <boxGeometry args={[0.04, 0.12, 0.015]} />
            <meshStandardMaterial color={secondaryClothColor} emissive={secondaryClothColor} emissiveIntensity={0.8} />
          </mesh>
          {/* Center Inward Bar */}
          <mesh position={[0.02, 0, 0]}>
            <boxGeometry args={[0.08, 0.04, 0.015]} />
            <meshStandardMaterial color="#ffffff" emissive="#ffffff" emissiveIntensity={0.9} />
          </mesh>
        </group>

        {/* Backpack Accessory */}
        {accessories?.backpack && (
          <group position={[0, 0.05, -0.28]}>
            <mesh castShadow>
              <boxGeometry args={[0.56, 0.68, 0.26]} />
              <meshStandardMaterial color="#78350f" roughness={0.9} />
            </mesh>
            <mesh position={[0, -0.15, -0.14]}>
              <boxGeometry args={[0.42, 0.24, 0.1]} />
              <meshStandardMaterial color="#92400e" roughness={0.9} />
            </mesh>
          </group>
        )}

        {/* ================= HEAD ================= */}
        <group ref={headRef} position={[0, 0.85, 0]} scale={body?.headSize || 1.0}>
          {/* Head Base Cube (Minecraft standard proportions) */}
          <mesh castShadow receiveShadow>
            <boxGeometry args={[0.72, 0.72, 0.72]} />
            <meshStandardMaterial color={skinColor} roughness={0.85} />
          </mesh>

          {/* ================= EYES ================= */}
          {/* Left Eye */}
          <group position={[-0.18 * (face?.eyeSpacing || 1.0), 0.04, 0.365]} scale={face?.eyeSize || 1.0}>
            {/* White Sclera */}
            <mesh>
              <boxGeometry args={[0.15, 0.15, 0.02]} />
              <meshBasicMaterial color="#ffffff" />
            </mesh>
            {/* Diamond Blue Iris */}
            <mesh position={[0.02, 0, 0.005]}>
              <boxGeometry args={[0.09, 0.09, 0.02]} />
              <meshStandardMaterial
                color={eyeColor}
                emissive={face?.eyeGlow ? eyeColor : '#000000'}
                emissiveIntensity={face?.eyeGlow ? 1.6 : 0}
              />
            </mesh>
            {/* Pupil Glint */}
            <mesh position={[0.04, 0.03, 0.012]}>
              <boxGeometry args={[0.035, 0.035, 0.01]} />
              <meshBasicMaterial color="#ffffff" />
            </mesh>
            {/* Eyelid for Blinking / Sleep */}
            <mesh ref={leftEyelidRef} position={[0, 0.01, 0.015]}>
              <boxGeometry args={[0.16, 0.16, 0.01]} />
              <meshStandardMaterial color={skinColor} />
            </mesh>
          </group>

          {/* Right Eye */}
          <group position={[0.18 * (face?.eyeSpacing || 1.0), 0.04, 0.365]} scale={face?.eyeSize || 1.0}>
            {/* White Sclera */}
            <mesh>
              <boxGeometry args={[0.15, 0.15, 0.02]} />
              <meshBasicMaterial color="#ffffff" />
            </mesh>
            {/* Diamond Blue Iris */}
            <mesh position={[-0.02, 0, 0.005]}>
              <boxGeometry args={[0.09, 0.09, 0.02]} />
              <meshStandardMaterial
                color={eyeColor}
                emissive={face?.eyeGlow ? eyeColor : '#000000'}
                emissiveIntensity={face?.eyeGlow ? 1.6 : 0}
              />
            </mesh>
            {/* Pupil Glint */}
            <mesh position={[-0.04, 0.03, 0.012]}>
              <boxGeometry args={[0.035, 0.035, 0.01]} />
              <meshBasicMaterial color="#ffffff" />
            </mesh>
            {/* Eyelid for Blinking / Sleep */}
            <mesh ref={rightEyelidRef} position={[0, 0.01, 0.015]}>
              <boxGeometry args={[0.16, 0.16, 0.01]} />
              <meshStandardMaterial color={skinColor} />
            </mesh>
          </group>

          {/* Eyebrows */}
          <mesh position={[-0.18 * (face?.eyeSpacing || 1.0), 0.16, 0.366]}>
            <boxGeometry args={[0.16, 0.04, 0.02]} />
            <meshStandardMaterial color={hairColor} />
          </mesh>
          <mesh position={[0.18 * (face?.eyeSpacing || 1.0), 0.16, 0.366]}>
            <boxGeometry args={[0.16, 0.04, 0.02]} />
            <meshStandardMaterial color={hairColor} />
          </mesh>

          {/* Mouth (Animates while speaking) */}
          <mesh ref={mouthRef} position={[0, -0.16, 0.366]}>
            <boxGeometry args={[0.18, 0.07, 0.02]} />
            <meshStandardMaterial color="#991b1b" />
          </mesh>

          {/* ================= HAIR ================= */}
          <group scale={hair?.length || 1.0}>
            {/* Hair Top Cap */}
            <mesh position={[0, 0.24, 0]}>
              <boxGeometry args={[0.78, 0.34, 0.78]} />
              <meshStandardMaterial color={hairColor} roughness={0.9} />
            </mesh>
            {/* Hair Back */}
            <mesh position={[0, -0.05, -0.24]}>
              <boxGeometry args={[0.78, 0.5, 0.36]} />
              <meshStandardMaterial color={hairColor} roughness={0.9} />
            </mesh>
            {/* Hair Front Bangs */}
            <mesh position={[0, 0.26, 0.38]}>
              <boxGeometry args={[0.68, 0.18, 0.08]} />
              <meshStandardMaterial color={hairColor} roughness={0.9} />
            </mesh>
            {/* Hair Sideburns */}
            <mesh position={[-0.38, 0.06, 0.15]}>
              <boxGeometry args={[0.06, 0.32, 0.28]} />
              <meshStandardMaterial color={hairColor} roughness={0.9} />
            </mesh>
            <mesh position={[0.38, 0.06, 0.15]}>
              <boxGeometry args={[0.06, 0.32, 0.28]} />
              <meshStandardMaterial color={hairColor} roughness={0.9} />
            </mesh>
          </group>

          {/* ================= GOKU HEADSET ================= */}
          {accessories?.headphones && (
            <group>
              {/* Headband Arch */}
              <mesh position={[0, 0.42, 0]}>
                <boxGeometry args={[0.84, 0.08, 0.18]} />
                <meshStandardMaterial color="#18181b" roughness={0.6} />
              </mesh>
              {/* Left Earcup */}
              <group position={[-0.43, 0.04, 0]}>
                <mesh>
                  <boxGeometry args={[0.12, 0.36, 0.36]} />
                  <meshStandardMaterial
                    color={headphoneColor}
                    emissive={headphoneColor}
                    emissiveIntensity={0.8}
                  />
                </mesh>
                {/* Inner Cushion */}
                <mesh position={[0.04, 0, 0]}>
                  <boxGeometry args={[0.04, 0.32, 0.32]} />
                  <meshStandardMaterial color="#09090b" />
                </mesh>
              </group>
              {/* Right Earcup */}
              <group position={[0.43, 0.04, 0]}>
                <mesh>
                  <boxGeometry args={[0.12, 0.36, 0.36]} />
                  <meshStandardMaterial
                    color={headphoneColor}
                    emissive={headphoneColor}
                    emissiveIntensity={0.8}
                  />
                </mesh>
                {/* Inner Cushion */}
                <mesh position={[-0.04, 0, 0]}>
                  <boxGeometry args={[0.04, 0.32, 0.32]} />
                  <meshStandardMaterial color="#09090b" />
                </mesh>
                {/* Headset Mic Boom */}
                <mesh position={[-0.02, -0.15, 0.2]} rotation={[0.4, 0, 0]}>
                  <boxGeometry args={[0.04, 0.04, 0.28]} />
                  <meshStandardMaterial color="#18181b" />
                </mesh>
                <mesh position={[-0.02, -0.22, 0.32]}>
                  <boxGeometry args={[0.06, 0.06, 0.08]} />
                  <meshStandardMaterial
                    color={headphoneColor}
                    emissive={headphoneColor}
                    emissiveIntensity={1.0}
                  />
                </mesh>
              </group>
            </group>
          )}

          {/* Visor / Glasses */}
          {accessories?.glasses === 'cyber_visor' && (
            <mesh position={[0, 0.05, 0.39]}>
              <boxGeometry args={[0.76, 0.18, 0.08]} />
              <meshStandardMaterial color="#00CFFF" emissive="#00CFFF" emissiveIntensity={1.4} />
            </mesh>
          )}
        </group>
      </group>

      {/* ================= LEFT ARM ================= */}
      <group
        ref={leftArmRef}
        position={[-0.54, 1.25, 0]}
        scale={[1.0, body?.armLength || 1.0, 1.0]}
      >
        <group position={[0, -0.45, 0]}>
          {/* Black Hoodie Sleeve */}
          <mesh castShadow position={[0, 0.16, 0]}>
            <boxGeometry args={[0.34, 0.62, 0.34]} />
            <meshStandardMaterial color={primaryClothColor} roughness={0.85} />
          </mesh>
          {/* Cyan Wristband / Cuff */}
          <mesh position={[0, -0.18, 0]}>
            <boxGeometry args={[0.35, 0.1, 0.35]} />
            <meshStandardMaterial color={secondaryClothColor} roughness={0.8} />
          </mesh>
          {/* Blocky Skin Hand */}
          <mesh castShadow position={[0, -0.32, 0]}>
            <boxGeometry args={[0.3, 0.22, 0.3]} />
            <meshStandardMaterial color={skinColor} roughness={0.8} />
          </mesh>
        </group>
      </group>

      {/* ================= RIGHT ARM ================= */}
      <group
        ref={rightArmRef}
        position={[0.54, 1.25, 0]}
        scale={[1.0, body?.armLength || 1.0, 1.0]}
      >
        <group position={[0, -0.45, 0]}>
          {/* Black Hoodie Sleeve */}
          <mesh castShadow position={[0, 0.16, 0]}>
            <boxGeometry args={[0.34, 0.62, 0.34]} />
            <meshStandardMaterial color={primaryClothColor} roughness={0.85} />
          </mesh>
          {/* Cyan Wristband / Cuff */}
          <mesh position={[0, -0.18, 0]}>
            <boxGeometry args={[0.35, 0.1, 0.35]} />
            <meshStandardMaterial color={secondaryClothColor} roughness={0.8} />
          </mesh>
          {/* Blocky Skin Hand */}
          <mesh castShadow position={[0, -0.32, 0]}>
            <boxGeometry args={[0.3, 0.22, 0.3]} />
            <meshStandardMaterial color={skinColor} roughness={0.8} />
          </mesh>
        </group>
      </group>

      {/* ================= LEFT LEG ================= */}
      <group
        ref={leftLegRef}
        position={[-0.18, 0.45, 0]}
        scale={[1.0, body?.legLength || 1.0, 1.0]}
      >
        <group position={[0, -0.45, 0]}>
          {/* Black Trousers */}
          <mesh castShadow position={[0, 0.08, 0]}>
            <boxGeometry args={[0.33, 0.74, 0.33]} />
            <meshStandardMaterial color="#18181b" roughness={0.9} />
          </mesh>
          {/* Cyan-and-White Blocky Sneaker */}
          <group position={[0, -0.38, 0.04]}>
            {/* Sneaker Upper (Cyan) */}
            <mesh castShadow position={[0, 0.04, 0]}>
              <boxGeometry args={[0.35, 0.16, 0.4]} />
              <meshStandardMaterial color={shoeColor} roughness={0.7} />
            </mesh>
            {/* White Rubber Sole */}
            <mesh position={[0, -0.06, 0]}>
              <boxGeometry args={[0.36, 0.06, 0.42]} />
              <meshStandardMaterial color="#ffffff" roughness={0.5} />
            </mesh>
            {/* White Sneaker Stripes */}
            <mesh position={[0.18, 0.04, 0]}>
              <boxGeometry args={[0.01, 0.06, 0.2]} />
              <meshBasicMaterial color="#ffffff" />
            </mesh>
            <mesh position={[-0.18, 0.04, 0]}>
              <boxGeometry args={[0.01, 0.06, 0.2]} />
              <meshBasicMaterial color="#ffffff" />
            </mesh>
          </group>
        </group>
      </group>

      {/* ================= RIGHT LEG ================= */}
      <group
        ref={rightLegRef}
        position={[0.18, 0.45, 0]}
        scale={[1.0, body?.legLength || 1.0, 1.0]}
      >
        <group position={[0, -0.45, 0]}>
          {/* Black Trousers */}
          <mesh castShadow position={[0, 0.08, 0]}>
            <boxGeometry args={[0.33, 0.74, 0.33]} />
            <meshStandardMaterial color="#18181b" roughness={0.9} />
          </mesh>
          {/* Cyan-and-White Blocky Sneaker */}
          <group position={[0, -0.38, 0.04]}>
            {/* Sneaker Upper (Cyan) */}
            <mesh castShadow position={[0, 0.04, 0]}>
              <boxGeometry args={[0.35, 0.16, 0.4]} />
              <meshStandardMaterial color={shoeColor} roughness={0.7} />
            </mesh>
            {/* White Rubber Sole */}
            <mesh position={[0, -0.06, 0]}>
              <boxGeometry args={[0.36, 0.06, 0.42]} />
              <meshStandardMaterial color="#ffffff" roughness={0.5} />
            </mesh>
            {/* White Sneaker Stripes */}
            <mesh position={[0.18, 0.04, 0]}>
              <boxGeometry args={[0.01, 0.06, 0.2]} />
              <meshBasicMaterial color="#ffffff" />
            </mesh>
            <mesh position={[-0.18, 0.04, 0]}>
              <boxGeometry args={[0.01, 0.06, 0.2]} />
              <meshBasicMaterial color="#ffffff" />
            </mesh>
          </group>
        </group>
      </group>
    </group>
  );
};
