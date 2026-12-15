import React from 'react';
import { AssistantState, CharacterConfig } from '../types';
import { CharacterRenderer, VoxelBiome } from './CharacterRenderer';

export type MinecraftBiome = VoxelBiome;

interface CharacterCanvasProps {
  config: CharacterConfig;
  state?: AssistantState;
  enableOrbit?: boolean;
  cameraPosition?: [number, number, number];
  className?: string;
  onClick?: () => void;
  characterType?: 'anime' | 'voxel';
  rotationAngle?: number;
  zoomLevel?: number;
  showPedestal?: boolean;
  transparentBackground?: boolean;
  biome?: VoxelBiome;
  previewScale?: number;
  paused?: boolean;
}

export const CharacterCanvas: React.FC<CharacterCanvasProps> = ({
  config,
  state = 'idle',
  enableOrbit = true,
  className = 'w-full h-full',
  onClick,
  rotationAngle = 0,
  zoomLevel = 0.7,
  showPedestal = true,
  transparentBackground = false,
  biome = 'plains',
  paused = false,
}) => {
  return (
    <CharacterRenderer
      config={config}
      state={state}
      enableOrbit={enableOrbit}
      rotationAngle={rotationAngle}
      zoomLevel={zoomLevel}
      showPedestal={showPedestal}
      transparentBackground={transparentBackground}
      biome={biome}
      className={className}
      onClick={onClick}
      paused={paused}
    />
  );
};
