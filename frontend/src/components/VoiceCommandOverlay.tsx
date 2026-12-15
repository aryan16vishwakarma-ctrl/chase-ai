import React from 'react';
import { useApp } from '../store/AppContext';
import { mcAudio } from '../utils/minecraftAudio';
import { PixelIcon } from './minecraft/PixelIcon';

export const VoiceCommandOverlay: React.FC = () => {
  const {
    isVoiceListening,
    voiceFeedback,
    stopVoiceCommand,
    isWakeWordActive,
  } = useApp();

  if (!isVoiceListening && !voiceFeedback) {
    return null;
  }

  return (
    <div className="fixed bottom-20 left-1/2 -translate-x-1/2 z-50 w-full max-w-xl px-4 pointer-events-auto font-mc select-none">
      <div className="mc-tex-dark-stone border-2 border-[#141917] shadow-[inset_2px_2px_0px_#686868,0_10px_28px_rgba(0,0,0,0.9)] p-4 flex flex-col gap-2.5">
        <div className="flex items-center justify-between pb-2 border-b-2 border-[#141917]">
          <div className="flex items-center gap-2.5">
            <PixelIcon name="mic" size={18} />
            <span className="text-[14px] font-bold text-[#F5F5F5] uppercase mc-shadow-sm">
              {isVoiceListening ? 'CHASE Voice Active' : voiceFeedback?.type || 'CHASE Voice'}
            </span>
            {isWakeWordActive && (
              <span className="text-[12px] px-2 py-0.5 bg-[#328C08] text-[#F5F5F5] border-2 border-[#92E72C]">
                "Hey CHASE"
              </span>
            )}
          </div>
          <button
            type="button"
            onClick={() => {
              mcAudio.playClick();
              stopVoiceCommand();
            }}
            aria-label="Stop Voice Command"
            className="w-7 h-7 bg-[#D82C26] border-2 border-[#141917] flex items-center justify-center hover:brightness-110"
          >
            <PixelIcon name="close" size={14} />
          </button>
        </div>

        <div className="py-1">
          <div className="text-[15px] font-bold text-[#F5F5F5] leading-relaxed">
            {voiceFeedback?.text || 'Speak your command now...'}
          </div>
          {voiceFeedback?.subtext && (
            <div className="text-[13px] text-[#00CDE8] mt-1">{voiceFeedback.subtext}</div>
          )}
        </div>

        {isVoiceListening && (
          <div className="flex items-center gap-1.5 pt-1">
            <span className="w-2.5 h-4 bg-[#00CDE8] animate-pulse [animation-delay:0ms]" />
            <span className="w-2.5 h-7 bg-[#539C24] animate-pulse [animation-delay:150ms]" />
            <span className="w-2.5 h-3 bg-[#00CDE8] animate-pulse [animation-delay:300ms]" />
            <span className="w-2.5 h-8 bg-[#EBC33F] animate-pulse [animation-delay:450ms]" />
            <span className="w-2.5 h-5 bg-[#00CDE8] animate-pulse [animation-delay:600ms]" />
            <span className="text-[12px] text-[#C6C6C6] ml-2">Listening for command...</span>
          </div>
        )}
      </div>
    </div>
  );
};
