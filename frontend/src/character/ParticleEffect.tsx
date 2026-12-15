import React, { useRef, useMemo } from 'react';
import { useFrame } from '@react-three/fiber';
import * as THREE from 'three';

interface ParticleEffectProps {
  type: string;
  count?: number;
}

export const ParticleEffect: React.FC<ParticleEffectProps> = ({ type, count = 35 }) => {
  const pointsRef = useRef<THREE.Points>(null);

  const [positions, colors, scales] = useMemo(() => {
    const pos = new Float32Array(count * 3);
    const col = new Float32Array(count * 3);
    const sca = new Float32Array(count);

    let colorPalette = [
      new THREE.Color('#06b6d4'),
      new THREE.Color('#22d3ee'),
      new THREE.Color('#a855f7'),
    ];

    if (type === 'ki_orbs') {
      colorPalette = [new THREE.Color('#06b6d4'), new THREE.Color('#38bdf8'), new THREE.Color('#ffffff')];
    } else if (type === 'flame_sparks') {
      colorPalette = [new THREE.Color('#ef4444'), new THREE.Color('#f97316'), new THREE.Color('#facc15')];
    } else if (type === 'cosmic_stardust') {
      colorPalette = [new THREE.Color('#e2e8f0'), new THREE.Color('#94a3b8'), new THREE.Color('#ffffff')];
    } else if (type === 'gem_sparkle') {
      colorPalette = [new THREE.Color('#38bdf8'), new THREE.Color('#7dd3fc'), new THREE.Color('#ffffff')];
    } else if (type === 'magic_runes') {
      colorPalette = [new THREE.Color('#8b5cf6'), new THREE.Color('#c084fc'), new THREE.Color('#f43f5e')];
    } else if (type === 'lightning') {
      colorPalette = [new THREE.Color('#facc15'), new THREE.Color('#67e8f9'), new THREE.Color('#ffffff')];
    } else if (type === 'snow_sparkles') {
      colorPalette = [new THREE.Color('#ffffff'), new THREE.Color('#e0f2fe'), new THREE.Color('#bae6fd')];
    } else if (type === 'zzz') {
      colorPalette = [new THREE.Color('#60a5fa'), new THREE.Color('#93c5fd'), new THREE.Color('#bfdbfe')];
    }

    for (let i = 0; i < count; i++) {
      pos[i * 3 + 0] = (Math.random() - 0.5) * 1.8;
      pos[i * 3 + 1] = Math.random() * 2.2 - 0.2;
      pos[i * 3 + 2] = (Math.random() - 0.5) * 1.8;

      const c = colorPalette[Math.floor(Math.random() * colorPalette.length)];
      col[i * 3 + 0] = c.r;
      col[i * 3 + 1] = c.g;
      col[i * 3 + 2] = c.b;

      sca[i] = Math.random() * 0.08 + 0.04;
    }

    return [pos, col, sca];
  }, [type, count]);

  useFrame((state, delta) => {
    if (!pointsRef.current) return;
    const posAttr = pointsRef.current.geometry.attributes.position as THREE.BufferAttribute;
    const array = posAttr.array as Float32Array;

    for (let i = 0; i < count; i++) {
      // Float upwards
      array[i * 3 + 1] += delta * (0.3 + (i % 5) * 0.1);
      // Gentle swirl
      array[i * 3 + 0] += Math.sin(state.clock.elapsedTime * 2 + i) * 0.003;
      array[i * 3 + 2] += Math.cos(state.clock.elapsedTime * 2 + i) * 0.003;

      // Reset when reaching top
      if (array[i * 3 + 1] > 2.6) {
        array[i * 3 + 1] = -0.2;
        array[i * 3 + 0] = (Math.random() - 0.5) * 1.8;
        array[i * 3 + 2] = (Math.random() - 0.5) * 1.8;
      }
    }
    posAttr.needsUpdate = true;
  });

  if (type === 'none') return null;

  return (
    <points ref={pointsRef}>
      <bufferGeometry>
        <bufferAttribute
          attach="attributes-position"
          args={[positions, 3]}
        />
        <bufferAttribute
          attach="attributes-color"
          args={[colors, 3]}
        />
      </bufferGeometry>
      <pointsMaterial
        size={0.07}
        vertexColors
        transparent
        opacity={0.85}
        blending={THREE.AdditiveBlending}
        depthWrite={false}
      />
    </points>
  );
};

