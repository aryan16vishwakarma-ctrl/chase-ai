import React from 'react';
import { mcAudio } from '../../utils/minecraftAudio';
import { PixelIcon } from './PixelIcon';

export const PixelInput: React.FC<
  React.InputHTMLAttributes<HTMLInputElement> & { label?: string }
> = ({ label, className = '', ...props }) => (
  <div className="w-full font-mc">
    {label && (
      <label className="block text-[13px] font-bold text-[#C6C6C6] mb-1 mc-shadow-sm">
        {label}
      </label>
    )}
    <input
      className={`w-full bg-[#141917] border-2 border-[#686868] px-3 py-2 text-[14px] text-[#F5F5F5] placeholder-[#686868] rounded-none outline-none focus:border-[#92E72C] shadow-[inset_2px_2px_0px_#0a0d0c] ${className}`}
      {...props}
    />
  </div>
);

export const PixelTextarea: React.FC<
  React.TextareaHTMLAttributes<HTMLTextAreaElement> & { label?: string }
> = ({ label, className = '', ...props }) => (
  <div className="w-full font-mc">
    {label && (
      <label className="block text-[13px] font-bold text-[#C6C6C6] mb-1 mc-shadow-sm">
        {label}
      </label>
    )}
    <textarea
      className={`w-full bg-[#141917] border-2 border-[#686868] px-3 py-2 text-[14px] text-[#F5F5F5] placeholder-[#686868] rounded-none outline-none focus:border-[#92E72C] shadow-[inset_2px_2px_0px_#0a0d0c] ${className}`}
      {...props}
    />
  </div>
);

export const PixelDropdown: React.FC<
  React.SelectHTMLAttributes<HTMLSelectElement> & { label?: string }
> = ({ label, children, className = '', ...props }) => (
  <div className="w-full font-mc">
    {label && (
      <label className="block text-[13px] font-bold text-[#C6C6C6] mb-1 mc-shadow-sm">
        {label}
      </label>
    )}
    <select
      className={`w-full bg-[#252B29] border-2 border-[#141917] shadow-[inset_2px_2px_0px_#686868] px-3 py-2 text-[14px] text-[#F5F5F5] rounded-none outline-none focus:border-[#92E72C] cursor-pointer ${className}`}
      {...props}
    >
      {children}
    </select>
  </div>
);

export const PixelCheckbox: React.FC<{
  checked: boolean;
  onChange: (checked: boolean) => void;
  label?: string;
}> = ({ checked, onChange, label }) => (
  <button
    type="button"
    onClick={() => {
      mcAudio.playPop();
      onChange(!checked);
    }}
    className="inline-flex items-center gap-2 font-mc text-[14px] text-[#F5F5F5] select-none cursor-pointer"
  >
    <span
      className={`w-5 h-5 border-2 border-[#141917] flex items-center justify-center ${
        checked ? 'bg-[#539C24] shadow-[inset_1px_1px_0px_#92E72C]' : 'bg-[#141917]'
      }`}
    >
      {checked && <PixelIcon name="check" size={14} />}
    </span>
    {label && <span>{label}</span>}
  </button>
);

export const PixelToggle: React.FC<{
  enabled: boolean;
  onToggle: (next: boolean) => void;
  onLabel?: string;
  offLabel?: string;
}> = ({ enabled, onToggle, onLabel = 'ON', offLabel = 'OFF' }) => (
  <button
    type="button"
    onClick={() => {
      mcAudio.playPop();
      onToggle(!enabled);
    }}
    className={`font-mc px-3 py-1 text-[13px] font-bold border-2 border-[#141917] transition-transform duration-100 active:translate-y-[1px] min-w-[72px] ${
      enabled
        ? 'mc-tex-grass-top text-[#F5F5F5] shadow-[inset_2px_2px_0px_#92E72C,inset_-2px_-2px_0px_#193516]'
        : 'bg-[#3b4240] text-[#C6C6C6] shadow-[inset_2px_2px_0px_#686868,inset_-2px_-2px_0px_#1f2422]'
    }`}
  >
    {enabled ? onLabel : offLabel}
  </button>
);

export const PixelSlider: React.FC<{
  value: number;
  min: number;
  max: number;
  step?: number;
  label?: string;
  displayValue?: string;
  onChange: (value: number) => void;
}> = ({ value, min, max, step = 1, label, displayValue, onChange }) => (
  <div className="w-full font-mc">
    {(label || displayValue) && (
      <div className="flex justify-between text-[13px] mb-1">
        <span className="text-[#C6C6C6]">{label}</span>
        <span className="text-[#92E72C] font-bold">{displayValue ?? value}</span>
      </div>
    )}
    <input
      type="range"
      min={min}
      max={max}
      step={step}
      value={value}
      onChange={(e) => onChange(parseFloat(e.target.value))}
      className="w-full h-3 bg-[#141917] border-2 border-[#686868] appearance-none cursor-pointer accent-[#539C24]"
    />
  </div>
);
