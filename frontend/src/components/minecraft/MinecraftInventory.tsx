import React from 'react';
import { mcAudio } from '../../utils/minecraftAudio';
import { PixelIcon, PixelIconName } from './PixelIcon';

export interface InventorySlotProps {
  pixelIcon?: PixelIconName;
  icon?: React.ReactNode;
  label?: string;
  count?: number | string;
  active?: boolean;
  onClick?: () => void;
  title?: string;
  className?: string;
  size?: 'sm' | 'md' | 'lg';
}

export const InventorySlot: React.FC<InventorySlotProps> = ({
  pixelIcon,
  icon,
  label,
  count,
  active = false,
  onClick,
  title,
  className = '',
  size = 'md',
}) => {
  const sizeClass =
    size === 'sm' ? 'w-11 h-11' : size === 'lg' ? 'w-16 h-16' : 'w-14 h-14';

  return (
    <button
      type="button"
      onClick={() => {
        mcAudio.playPop();
        onClick?.();
      }}
      title={title || label}
      className={`font-mc relative flex flex-col items-center justify-center transition-transform duration-100 active:translate-y-[1px] select-none ${sizeClass} ${
        active
          ? 'bg-[#328C08]/55 border-2 border-[#92E72C] shadow-[inset_2px_2px_0px_#92E72C]'
          : 'mc-tex-inventory-slot border-2 border-[#141917] hover:brightness-110'
      } ${className}`}
    >
      {pixelIcon ? (
        <PixelIcon name={pixelIcon} size={size === 'sm' ? 22 : size === 'lg' ? 32 : 26} />
      ) : (
        icon
      )}
      {label && (
        <span className="text-[11px] leading-none mt-0.5 text-[#F5F5F5] mc-shadow-sm truncate max-w-full px-1">
          {label}
        </span>
      )}
      {count !== undefined && (
        <span className="absolute bottom-0.5 right-1 text-[11px] font-bold text-[#F5F5F5] mc-shadow-sm">
          {count}
        </span>
      )}
    </button>
  );
};

export const InventoryGrid: React.FC<{
  children: React.ReactNode;
  cols?: string;
  className?: string;
}> = ({ children, cols = 'grid-cols-3 sm:grid-cols-6', className = '' }) => (
  <div className={`grid ${cols} gap-2 p-2.5 bg-[#252B29] mc-border-recessed ${className}`}>
    {children}
  </div>
);
