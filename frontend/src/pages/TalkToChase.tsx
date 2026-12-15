import React, { useState, useEffect, useRef } from 'react';
import { CharacterCanvas } from '../character/CharacterCanvas';
import { useApp } from '../store/AppContext';
import { api } from '../services/api';
import { Message } from '../types';
import { mcAudio } from '../utils/minecraftAudio';
import { useMinecraftTheme } from '../theme/minecraft/MinecraftThemeProvider';
import { MinecraftButton } from '../components/minecraft/MinecraftButtons';
import { GrassPanelHeader } from '../components/minecraft/MinecraftPanels';
import { PixelDropdown, PixelInput } from '../components/minecraft/MinecraftForms';
import { PixelIcon } from '../components/minecraft/PixelIcon';
import { McBadge } from '../components/minecraft/McBadge';

export const TalkToChase: React.FC = () => {
  const {
    characterConfig,
    characterState,
    setCharacterState,
    setCurrentSpeechText,
    isVoiceListening,
    startVoiceCommand,
    stopVoiceCommand,
    lastVoiceExchange,
    speakText: appSpeakText,
  } = useApp();
  const { theme } = useMinecraftTheme();

  const [messages, setMessages] = useState<Message[]>([
    {
      id: 'welcome',
      role: 'assistant',
      content:
        'Hello! I am CHASE, your Minecraft desktop companion. Ask me anything or speak commands to launch apps, play Spotify music, check Gmail, manage files, or customize my 3D skin!',
      created_at: new Date().toLocaleTimeString(),
    },
  ]);
  const [inputText, setInputText] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [ttsEnabled, setTtsEnabled] = useState(true);
  const [selectedModel, setSelectedModel] = useState<string>('qwen2.5:3b');
  const [conversationId, setConversationId] = useState<string | undefined>(undefined);

  const messagesEndRef = useRef<HTMLDivElement>(null);
  const lastProcessedVoiceRef = useRef<string>('');

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isLoading]);

  useEffect(() => {
    if (lastVoiceExchange && lastVoiceExchange.timestamp !== lastProcessedVoiceRef.current) {
      lastProcessedVoiceRef.current = lastVoiceExchange.timestamp;
      setMessages((prev) => [
        ...prev,
        {
          id: `${Date.now()}-u`,
          role: 'user',
          content: lastVoiceExchange.user,
          created_at: lastVoiceExchange.timestamp,
        },
        {
          id: `${Date.now()}-a`,
          role: 'assistant',
          content: lastVoiceExchange.assistant,
          tool_results: lastVoiceExchange.tools,
          created_at: lastVoiceExchange.timestamp,
        },
      ]);
    }
  }, [lastVoiceExchange]);

  const handleSendMessage = async (customText?: string) => {
    const textToSend = customText || inputText;
    if (!textToSend.trim() || isLoading) return;

    mcAudio.playClick();
    setInputText('');
    setMessages((prev) => [
      ...prev,
      {
        id: Date.now().toString(),
        role: 'user',
        content: textToSend,
        created_at: new Date().toLocaleTimeString(),
      },
    ]);

    setIsLoading(true);
    setCharacterState('thinking');
    setCurrentSpeechText(`Thinking about: "${textToSend.slice(0, 32)}..."`);

    try {
      const resp = await api.chat({
        conversation_id: conversationId,
        message: textToSend,
        model: selectedModel,
        temperature: 0.7,
      });

      if (!conversationId && resp.conversation_id) {
        setConversationId(resp.conversation_id);
      }

      const asstMsg: Message = {
        id: resp.message_id || (Date.now() + 1).toString(),
        role: 'assistant',
        content: resp.content,
        tool_calls: resp.tool_calls,
        tool_results: resp.executed_tools,
        created_at: new Date().toLocaleTimeString(),
      };

      setMessages((prev) => [...prev, asstMsg]);
      setCurrentSpeechText(resp.content);

      if (resp.executed_tools && resp.executed_tools.length > 0) {
        mcAudio.playLevelUp();
        setCharacterState('happy');
      } else {
        setCharacterState('speaking');
      }

      if (ttsEnabled) {
        appSpeakText(resp.content);
      } else {
        setTimeout(() => setCharacterState('idle'), 3000);
      }
    } catch (e: any) {
      setCharacterState('error');
      setCurrentSpeechText('Unable to reach local AI service.');
      setMessages((prev) => [
        ...prev,
        {
          id: Date.now().toString(),
          role: 'assistant',
          content: `Error: ${e.message || 'Unable to contact local AI backend.'}`,
          created_at: new Date().toLocaleTimeString(),
        },
      ]);
      setTimeout(() => setCharacterState('idle'), 3500);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="h-full flex flex-col lg:flex-row mc-stone-bg overflow-hidden font-mc select-none">
      {/* Left: Minecraft Dialogue Console */}
      <div className="flex-1 flex flex-col min-h-0 border-r-0 lg:border-r-4 border-[#141917]">
        <GrassPanelHeader
          title="TALK TO CHASE — DIALOGUE CHAMBER"
          subtitle="Offline AI & Voice Command Interface"
          pixelIcon="speech"
          right={
            <div className="flex items-center gap-2">
              <div className="w-44 hidden sm:block">
                <PixelDropdown
                  value={selectedModel}
                  onChange={(e) => {
                    mcAudio.playPop();
                    setSelectedModel(e.target.value);
                  }}
                  className="py-1 text-[12px]"
                >
                  <option value="qwen2.5:3b">Qwen 2.5 3B</option>
                  <option value="qwen2.5:1.5b">Qwen 2.5 1.5B</option>
                  <option value="qwen2.5:7b">Qwen 2.5 7B</option>
                  <option value="llama3.2:3b">Llama 3.2 3B</option>
                  <option value="local-fallback">CHASE Rule Engine</option>
                </PixelDropdown>
              </div>
              <MinecraftButton
                size="xs"
                variant={ttsEnabled ? 'grass' : 'stone'}
                pixelIcon="speaker"
                onClick={() => setTtsEnabled(!ttsEnabled)}
              >
                TTS
              </MinecraftButton>
              <MinecraftButton
                size="xs"
                variant="redstone"
                pixelIcon="trash"
                onClick={() => {
                  setMessages([]);
                  setConversationId(undefined);
                }}
              >
                RESET
              </MinecraftButton>
            </div>
          }
        />

        {/* Dialogue Stream */}
        <div className="flex-1 overflow-y-auto p-4 space-y-3 bg-[#141917]/90">
          {messages.map((msg) => {
            const isUser = msg.role === 'user';
            return (
              <div
                key={msg.id}
                className={`flex items-start gap-3 ${isUser ? 'flex-row-reverse' : 'flex-row'}`}
              >
                <div
                  className={`w-10 h-10 border-2 border-[#141917] flex items-center justify-center shrink-0 ${
                    isUser ? 'mc-tex-oak' : 'mc-tex-grass-top'
                  }`}
                >
                  <PixelIcon name={isUser ? 'player' : 'creeper'} size={24} />
                </div>

                <div
                  className={`max-w-[82%] p-3 border-2 border-[#141917] ${
                    isUser
                      ? 'mc-tex-dirt shadow-[inset_2px_2px_0_#a67440,inset_-2px_-2px_0_#452b14]'
                      : 'bg-[#252B29] shadow-[inset_2px_2px_0_#686868,inset_-2px_-2px_0_#141917]'
                  }`}
                >
                  <div className="flex items-center justify-between gap-4 pb-1 mb-1.5 border-b border-black/30 text-[12px] font-bold">
                    <span className={isUser ? 'text-[#EBC33F]' : 'text-[#92E72C]'}>
                      {isUser ? 'YOU' : 'CHASE'}
                    </span>
                    <span className="text-[#C6C6C6] text-[11px]">{msg.created_at}</span>
                  </div>
                  <p className="whitespace-pre-wrap text-[14px] text-[#F5F5F5] leading-relaxed">
                    {msg.content}
                  </p>

                  {msg.tool_results && msg.tool_results.length > 0 && (
                    <div className="mt-2.5 pt-2 border-t border-black/40 space-y-1.5">
                      <div className="text-[12px] text-[#00CDE8] font-bold flex items-center gap-1.5">
                        <PixelIcon name="repeater" size={14} />
                        <span>TOOLS EXECUTED:</span>
                      </div>
                      {msg.tool_results.map((tr, idx) => (
                        <div key={idx} className="p-2 bg-[#141917] border border-[#686868] text-[12px]">
                          <div className="flex items-center justify-between font-bold">
                            <span className="text-[#92E72C]">{tr.tool}</span>
                            <McBadge variant={tr.result?.success ? 'emerald' : 'red'}>
                              {tr.result?.success ? 'SUCCESS' : 'FAILED'}
                            </McBadge>
                          </div>
                          {tr.result?.message && (
                            <p className="text-[#C6C6C6] mt-1">{tr.result.message}</p>
                          )}
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            );
          })}

          {isLoading && (
            <div className="flex items-center gap-2 text-[#00CDE8] text-[13px] pl-12">
              <PixelIcon name="repeater" size={16} />
              <span>CHASE is crafting response...</span>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        {/* Quick Prompts */}
        <div className="px-3 py-2 bg-[#191d1c] border-t-2 border-[#141917] flex items-center gap-2 overflow-x-auto">
          <span className="text-[12px] text-[#92E72C] font-bold shrink-0">QUICK:</span>
          {[
            'Open Calculator',
            'Take a screenshot',
            'Volume up',
            'What is my battery level?',
            'Check my latest emails',
            'What is my schedule today?',
          ].map((prompt, idx) => (
            <MinecraftButton
              key={idx}
              size="xs"
              variant="stone"
              onClick={() => handleSendMessage(prompt)}
              className="shrink-0"
            >
              {prompt}
            </MinecraftButton>
          ))}
        </div>

        {/* Input Bar */}
        <form
          onSubmit={(e) => {
            e.preventDefault();
            handleSendMessage();
          }}
          className="p-3 bg-[#252B29] border-t-4 border-[#141917] flex items-center gap-2"
        >
          <MinecraftButton
            type="button"
            variant={isVoiceListening ? 'redstone' : 'diamond'}
            pixelIcon="mic"
            onClick={() => (isVoiceListening ? stopVoiceCommand() : startVoiceCommand())}
            title={isVoiceListening ? 'Stop listening' : 'Voice command'}
          >
            {isVoiceListening ? 'STOP' : 'VOICE'}
          </MinecraftButton>

          <div className="flex-1">
            <PixelInput
              value={inputText}
              onChange={(e) => setInputText(e.target.value)}
              placeholder="Ask CHASE or type a command (e.g. 'Open Notepad', 'Play Spotify')..."
            />
          </div>

          <MinecraftButton
            type="submit"
            variant="grass"
            pixelIcon="speech"
            disabled={!inputText.trim() || isLoading}
          >
            SEND
          </MinecraftButton>
        </form>
      </div>

      {/* Right Side: Live 3D Companion Chamber */}
      <div className="hidden lg:flex w-80 xl:w-96 bg-[#191d1c] flex-col p-3.5 justify-between gap-3 shrink-0">
        <div className="mc-tex-grass-top border-2 border-[#141917] p-2.5 flex items-center justify-between">
          <span className="text-[14px] font-bold text-[#F5F5F5] mc-shadow-sm">COMPANION CHAMBER</span>
          <McBadge variant="cyan">{characterState}</McBadge>
        </div>

        <div className="flex-1 min-h-[260px] border-2 border-[#141917] bg-[#141917]">
          <CharacterCanvas
            config={characterConfig}
            state={characterState}
            showPedestal={true}
            biome={theme.biome as any}
            className="w-full h-full"
          />
        </div>

        <div className="p-2.5 bg-[#252B29] mc-border-recessed space-y-2">
          <div className="text-[12px] text-[#C6C6C6] font-bold uppercase text-center">
            Animation State Overrides
          </div>
          <div className="grid grid-cols-4 gap-1.5">
            {(['idle', 'thinking', 'speaking', 'happy', 'sleeping', 'walking', 'running', 'interacting'] as const).map(
              (st) => (
                <MinecraftButton
                  key={st}
                  size="xs"
                  active={characterState === st}
                  onClick={() => setCharacterState(st)}
                  className="uppercase text-[11px] px-1"
                >
                  {st}
                </MinecraftButton>
              )
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
