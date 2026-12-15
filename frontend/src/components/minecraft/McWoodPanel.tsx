import React from 'react';
import { MinecraftPanel } from './MinecraftPanels';
import { PixelIconName } from './PixelIcon';

export const McWoodPanel: React.FC<{
  children: React.ReactNode;
  title?: string;
  subtitle?: string;
  icon?: React.ReactNode;
  pixelIcon?: PixelIconName;
  headerRight?: React.ReactNode;
  className?: string;
  bodyClassName?: string;
}> = ({ children, title, subtitle, icon, pixelIcon, headerRight, className = '', bodyClassName = '' }) => (
  <MinecraftPanel
    title={title}
    subtitle={subtitle}
    icon={icon}
    pixelIcon={pixelIcon}
    headerRight={headerRight}
    surface="oak"
    headerStyle="wood"
    className={className}
    bodyClassName={bodyClassName}
  >
    {children}
  </MinecraftPanel>
);
