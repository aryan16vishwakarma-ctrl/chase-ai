import React from 'react';
import { MinecraftPanel } from './MinecraftPanels';
import { PixelIconName } from './PixelIcon';

export const McStonePanel: React.FC<{
  children: React.ReactNode;
  title?: string;
  subtitle?: string;
  icon?: React.ReactNode;
  pixelIcon?: PixelIconName;
  headerRight?: React.ReactNode;
  headerAction?: React.ReactNode;
  className?: string;
  bodyClassName?: string;
}> = ({ children, title, subtitle, icon, pixelIcon, headerRight, headerAction, className = '', bodyClassName = '' }) => (
  <MinecraftPanel
    title={title}
    subtitle={subtitle}
    icon={icon}
    pixelIcon={pixelIcon}
    headerRight={headerRight ?? headerAction}
    surface="dark-stone"
    headerStyle="stone"
    className={className}
    bodyClassName={bodyClassName}
  >
    {children}
  </MinecraftPanel>
);
