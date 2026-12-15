import React from 'react';

export const McBadge: React.FC<{
  children: React.ReactNode;
  variant?: 'green' | 'cyan' | 'red' | 'gold' | 'stone' | 'purple' | 'emerald';
  className?: string;
}> = ({ children, variant = 'stone', className = '' }) => {
  const styles: Record<string, string> = {
    green: 'bg-[#328C08] text-[#F5F5F5] border-[#92E72C]',
    emerald: 'bg-[#27C95B] text-[#141917] border-[#92E72C] font-bold',
    cyan: 'bg-[#00CDE8] text-[#141917] border-[#90f4ff] font-bold',
    red: 'bg-[#D82C26] text-[#F5F5F5] border-[#ff7873]',
    gold: 'bg-[#EBC33F] text-[#141917] border-[#fff2a6] font-bold',
    purple: 'bg-[#4E2A84] text-[#F5F5F5] border-[#a87ff0]',
    stone: 'bg-[#252B29] text-[#C6C6C6] border-[#686868]',
  };
  return (
    <span
      className={`font-mc inline-flex items-center gap-1 px-2 py-0.5 text-[12px] border-2 uppercase tracking-wide ${
        styles[variant] || styles.stone
      } ${className}`}
    >
      {children}
    </span>
  );
};
