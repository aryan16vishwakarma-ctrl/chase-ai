import React from 'react';
import { mcAudio } from '../../utils/minecraftAudio';
import { PixelIcon, PixelIconName } from './PixelIcon';

export type MinecraftButtonVariant =
  | 'stone'
  | 'grass'
  | 'green'
  | 'wood'
  | 'emerald'
  | 'redstone'
  | 'red'
  | 'diamond'
  | 'cyan'
  | 'gold';

export interface MinecraftButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: MinecraftButtonVariant;
  size?: 'xs' | 'sm' | 'md' | 'lg';
  active?: boolean;
  pixelIcon?: PixelIconName;
  icon?: React.ReactNode;
  sound?: boolean;
}

export const MinecraftButton: React.FC<MinecraftButtonProps> = ({
  children,
  onClick,
  variant = 'stone',
  size = 'md',
  active = false,
  pixelIcon,
  icon,
  sound = true,
  className = '',
  disabled = false,
  type = 'button',
  ...rest
}) => {
  const effectiveVariant: MinecraftButtonVariant = active ? 'grass' : variant;

  const getVariantClasses = () => {
    if (disabled) {
      return 'bg-[#252B29] text-[#686868] border-2 border-[#141917] shadow-none cursor-not-allowed opacity-70';
    }
    switch (effectiveVariant) {
      case 'grass':
      case 'green':
        return 'mc-tex-grass-top text-[#F5F5F5] border-2 border-[#141917] shadow-[inset_2px_2px_0px_#92E72C,inset_-2px_-3px_0px_#193516] hover:brightness-110 active:translate-y-[2px] active:shadow-[inset_2px_2px_0px_#193516,inset_-1px_-1px_0px_#92E72C]';
      case 'emerald':
        return 'bg-[#27C95B] text-[#141917] font-bold border-2 border-[#141917] shadow-[inset_2px_2px_0px_#92E72C,inset_-2px_-3px_0px_#147533] hover:brightness-110 active:translate-y-[2px]';
      case 'wood':
        return 'mc-tex-oak text-[#F5F5F5] border-2 border-[#141917] shadow-[inset_2px_2px_0px_#d5b276,inset_-2px_-3px_0px_#5c3c1e] hover:brightness-110 active:translate-y-[2px]';
      case 'redstone':
      case 'red':
        return 'bg-[#D82C26] text-[#F5F5F5] border-2 border-[#141917] shadow-[inset_2px_2px_0px_#ff7873,inset_-2px_-3px_0px_#6b100d] hover:brightness-110 active:translate-y-[2px]';
      case 'diamond':
      case 'cyan':
        return 'bg-[#0099B0] text-[#F5F5F5] border-2 border-[#141917] shadow-[inset_2px_2px_0px_#5cf0ff,inset_-2px_-3px_0px_#00515e] hover:brightness-110 active:translate-y-[2px]';
      case 'gold':
        return 'bg-[#EBC33F] text-[#141917] font-bold border-2 border-[#141917] shadow-[inset_2px_2px_0px_#fff2a6,inset_-2px_-3px_0px_#8c6b11] hover:brightness-110 active:translate-y-[2px]';
      case 'stone':
      default:
        return 'mc-tex-stone-brick text-[#F5F5F5] border-2 border-[#141917] shadow-[inset_2px_2px_0px_#9ea4a2,inset_-2px_-3px_0px_#3a3f3d] hover:brightness-115 active:translate-y-[2px] active:shadow-[inset_2px_2px_0px_#3a3f3d,inset_-1px_-1px_0px_#9ea4a2]';
    }
  };

  const getSizeClasses = () => {
    switch (size) {
      case 'xs':
        return 'px-2 py-1 text-[12px]';
      case 'sm':
        return 'px-2.5 py-1.5 text-[13px]';
      case 'lg':
        return 'px-5 py-3 text-[16px]';
      case 'md':
      default:
        return 'px-3.5 py-2 text-[14px]';
    }
  };

  return (
    <button
      type={type}
      disabled={disabled}
      onClick={(e) => {
        if (disabled) return;
        if (sound) mcAudio.playClick();
        onClick?.(e);
      }}
      className={`font-mc inline-flex items-center justify-center gap-2 rounded-none transition-[transform,filter] duration-100 select-none focus-visible:outline focus-visible:outline-2 focus-visible:outline-[#92E72C] focus-visible:outline-offset-2 ${
        effectiveVariant === 'emerald' || effectiveVariant === 'gold' ? '' : 'mc-shadow-sm'
      } ${getVariantClasses()} ${getSizeClasses()} ${className}`}
      {...rest}
    >
      {pixelIcon && <PixelIcon name={pixelIcon} size={size === 'lg' ? 20 : 16} />}
      {!pixelIcon && icon && <span className="flex-shrink-0">{icon}</span>}
      {children}
    </button>
  );
};

export const GrassButton: React.FC<MinecraftButtonProps> = (props) => (
  <MinecraftButton {...props} variant="grass" />
);
export const StoneButton: React.FC<MinecraftButtonProps> = (props) => (
  <MinecraftButton {...props} variant="stone" />
);
export const WoodButton: React.FC<MinecraftButtonProps> = (props) => (
  <MinecraftButton {...props} variant="wood" />
);
export const EmeraldButton: React.FC<MinecraftButtonProps> = (props) => (
  <MinecraftButton {...props} variant="emerald" />
);
export const RedstoneButton: React.FC<MinecraftButtonProps> = (props) => (
  <MinecraftButton {...props} variant="redstone" />
);

// Backward compatibility alias
export const McButton = MinecraftButton;
