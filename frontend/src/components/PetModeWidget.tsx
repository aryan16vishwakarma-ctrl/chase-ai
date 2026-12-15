import React from 'react';
import { CharacterCanvas } from '../character/CharacterCanvas';
import { useApp } from '../store/AppContext';
import { mcAudio } from '../utils/minecraftAudio';
import { MinecraftButton } from './minecraft/MinecraftButtons';
import { PixelIcon } from './minecraft/PixelIcon';

export const PetModeWidget: React.FC = () => {
  const {
    characterConfig,
    characterState,
    setCharacterState,
    setIsPetMode,
    currentSpeechText,
    setCurrentSpeechText,
    isVoiceListening,
    startVoiceCommand,
    stopVoiceCommand,
  } = useApp();

  const handleQuickInteraction = (action: 'wave' | 'cheer' | 'think' | 'sleep') => {
    mcAudio.playPop();
    if (action === 'wave') {
      setCharacterState('greeting');
      setCurrentSpeechText("Hey! Ready whenever you need me.");
      setTimeout(() => setCharacterState('idle'), 3500);
    } else if (action === 'cheer') {
      mcAudio.playLevelUp();
      setCharacterState('happy');
      setCurrentSpeechText("Task ready! Let's get things done.");
      setTimeout(() => setCharacterState('idle'), 3500);
    } else if (action === 'think') {
      setCharacterState('thinking');
      setCurrentSpeechText("Processing next action...");
      setTimeout(() => setCharacterState('idle'), 3500);
    } else if (action === 'sleep') {
      setCharacterState('sleeping');
      setCurrentSpeechText("Resting in power-saving mode... Zzz...");
      setTimeout(() => setCharacterState('idle'), 4000);
    }
  };

  return (
    <div className="fixed inset-0 flex items-center justify-center p-4 bg-black/75 z-50 font-mc select-none">
      <div className="w-80 mc-tex-dark-stone mc-border-stone shadow-[0_12px_32px_rgba(0,0,0,0.9)] flex flex-col">
        <div className="mc-tex-grass-top px-3 py-2 border-b-2 border-[#141917] flex items-center justify-between">
          <div className="flex items-center gap-2">
            <PixelIcon name="creeper" size={18} />
            <span className="text-[14px] font-bold text-[#F5F5F5] mc-shadow-sm uppercase">
              CHASE DESKTOP PET
            </span>
          </div>
          <MinecraftButton
            variant="stone"
            size="xs"
            pixelIcon="maximize"
            onClick={() => setIsPetMode(false)}
            title="Expand to Full Workspace"
          />
        </div>

        <div className="p-3">
          <div className="p-2.5 bg-[#141917] border-2 border-[#686868] text-[13px] text-[#F5F5F5]">
            <div className="flex items-start gap-2">
              <span className="px-1.5 py-0.5 bg-[#328C08] text-[#F5F5F5] border border-[#92E72C] text-[11px] font-bold">
                CHASE
              </span>
              <p className="leading-snug">{currentSpeechText}</p>
            </div>
          </div>
        </div>

        <div className="h-64 relative cursor-pointer px-2" onClick={() => handleQuickInteraction('wave')}>
          <CharacterCanvas
            config={characterConfig}
            state={characterState}
            enableOrbit={true}
            showPedestal={true}
            biome={characterConfig.biome || 'plains'}
            className="w-full h-full border-2 border-[#141917]"
          />
        </div>

        <div className="p-2.5 bg-[#191d1c] border-t-2 border-[#141917] flex items-center justify-between gap-2">
          <div className="flex items-center gap-1.5">
            <MinecraftButton variant="stone" size="xs" pixelIcon="pose" onClick={() => handleQuickInteraction('wave')} title="Wave" />
            <MinecraftButton variant="grass" size="xs" pixelIcon="emerald" onClick={() => handleQuickInteraction('cheer')} title="Celebrate" />
            <MinecraftButton variant="stone" size="xs" pixelIcon="info" onClick={() => handleQuickInteraction('think')} title="Think" />
            <MinecraftButton variant="stone" size="xs" pixelIcon="clock" onClick={() => handleQuickInteraction('sleep')} title="Sleep" />
          </div>
          <MinecraftButton
            variant={isVoiceListening ? 'redstone' : 'diamond'}
            size="xs"
            pixelIcon="mic"
            onClick={() => (isVoiceListening ? stopVoiceCommand() : startVoiceCommand())}
          >
            {isVoiceListening ? 'STOP' : 'VOICE'}
          </MinecraftButton>
        </div>
      </div>
    </div>
  );
};
