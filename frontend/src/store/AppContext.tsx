import React, { createContext, useContext, useState, useEffect, useRef, ReactNode } from 'react';
import {
  CharacterConfig,
  CharacterPreset,
  AssistantState,
  SystemTelemetry,
  Message
} from '../types';
import { DEFAULT_CHARACTER_CONFIG, TRANSFORMATION_PRESETS } from '../character/CharacterConfig';
import { api } from '../services/api';

export interface VoiceFeedback {
  type: 'listening' | 'processing' | 'response' | 'error';
  text: string;
  subtext?: string;
}

export interface VoiceExchange {
  user: string;
  assistant: string;
  tools?: any[];
  timestamp: string;
}

interface AppContextType {
  activePage: string;
  setActivePage: (page: string) => void;
  characterConfig: CharacterConfig;
  setCharacterConfig: (cfg: CharacterConfig | ((prev: CharacterConfig) => CharacterConfig)) => void;
  characterState: AssistantState;
  setCharacterState: (state: AssistantState) => void;
  presets: CharacterPreset[];
  loadPresets: () => Promise<void>;
  applyPreset: (preset: CharacterPreset) => Promise<void>;
  isPetMode: boolean;
  setIsPetMode: (pet: boolean) => void;
  isCompanionEnabled: boolean;
  toggleDesktopCompanion: () => Promise<void>;
  connectedAppsTab: 'gmail' | 'spotify' | 'calendar' | 'drive';
  setConnectedAppsTab: (tab: 'gmail' | 'spotify' | 'calendar' | 'drive') => void;
  telemetry: SystemTelemetry | null;
  aiStatus: any;
  isOnline: boolean;
  refreshSystemStatus: () => Promise<void>;
  currentSpeechText: string;
  setCurrentSpeechText: (txt: string) => void;

  // Voice Command Features
  isVoiceListening: boolean;
  isWakeWordActive: boolean;
  voiceFeedback: VoiceFeedback | null;
  startVoiceCommand: () => void;
  stopVoiceCommand: () => void;
  toggleWakeWord: () => void;
  speakText: (text: string, onEnd?: () => void) => void;
  lastVoiceExchange: VoiceExchange | null;
}

const AppContext = createContext<AppContextType | undefined>(undefined);

export const AppProvider: React.FC<{ children: ReactNode }> = ({ children }) => {
  const [activePage, setActivePage] = useState<string>('dashboard');
  const [characterConfig, setCharacterConfig] = useState<CharacterConfig>(DEFAULT_CHARACTER_CONFIG);
  const [characterState, setCharacterState] = useState<AssistantState>('idle');
  const [presets, setPresets] = useState<CharacterPreset[]>([]);
  const [isPetMode, setIsPetMode] = useState<boolean>(false);
  const [isCompanionEnabled, setIsCompanionEnabled] = useState<boolean>(false);
  const [connectedAppsTab, setConnectedAppsTab] = useState<'gmail' | 'spotify' | 'calendar' | 'drive'>('gmail');
  const [telemetry, setTelemetry] = useState<SystemTelemetry | null>(null);
  const [aiStatus, setAiStatus] = useState<any>(null);
  const [isOnline, setIsOnline] = useState<boolean>(true);
  const [currentSpeechText, setCurrentSpeechText] = useState<string>("Hello! I am CHASE, your personal AI companion.");

  // Voice Command State
  const [isVoiceListening, setIsVoiceListening] = useState<boolean>(false);
  const [isWakeWordActive, setIsWakeWordActive] = useState<boolean>(false);
  const [voiceFeedback, setVoiceFeedback] = useState<VoiceFeedback | null>(null);
  const [lastVoiceExchange, setLastVoiceExchange] = useState<VoiceExchange | null>(null);

  const recognitionRef = useRef<any>(null);
  const wakeWordRecognitionRef = useRef<any>(null);
  const feedbackTimeoutRef = useRef<any>(null);
  const wakeWordTimeoutRef = useRef<any>(null);
  const speechHeartbeatRef = useRef<any>(null);

  const isVoiceListeningRef = useRef<boolean>(false);
  const isWakeWordActiveRef = useRef<boolean>(false);
  const isProcessingCommandRef = useRef<boolean>(false);
  const isSpeakingRef = useRef<boolean>(false);

  const pauseWakeWord = () => {
    if (wakeWordTimeoutRef.current) {
      clearTimeout(wakeWordTimeoutRef.current);
      wakeWordTimeoutRef.current = null;
    }
    if (wakeWordRecognitionRef.current) {
      try {
        wakeWordRecognitionRef.current.abort();
      } catch {}
    }
  };

  const safeResumeWakeWord = () => {
    if (wakeWordTimeoutRef.current) {
      clearTimeout(wakeWordTimeoutRef.current);
    }
    wakeWordTimeoutRef.current = setTimeout(() => {
      if (
        isWakeWordActiveRef.current &&
        !isVoiceListeningRef.current &&
        !isProcessingCommandRef.current &&
        !isSpeakingRef.current &&
        wakeWordRecognitionRef.current
      ) {
        try {
          wakeWordRecognitionRef.current.start();
        } catch {}
      }
    }, 400);
  };

  const cleanTextForSpeech = (text: string): string => {
    let clean = text
      .replace(/[*#_`~>]/g, '')
      .replace(/\[([^\]]+)\]\([^)]+\)/g, '$1')
      .replace(/https?:\/\/\S+/g, 'link')
      .replace(/\b([a-zA-Z0-9_\-]+)\.(py|tsx?|jsx?|json|html|css|exe)\b/g, '$1')
      .trim();

    if (clean.length > 280) {
      const sentences = clean.split(/(?<=[.!?])\s+/);
      clean = sentences.slice(0, 2).join(' ');
      if (clean.length > 280) {
        clean = clean.slice(0, 277) + '...';
      }
    }
    return clean;
  };

  const speakText = (text: string, onEnd?: () => void) => {
    if (!window.speechSynthesis) {
      if (onEnd) onEnd();
      return;
    }

    // Cancel ongoing speech and pause wake-word detection so mic doesn't hear assistant
    window.speechSynthesis.cancel();
    if (speechHeartbeatRef.current) {
      clearInterval(speechHeartbeatRef.current);
      speechHeartbeatRef.current = null;
    }
    pauseWakeWord();
    isSpeakingRef.current = true;

    if (window.speechSynthesis.paused) {
      try { window.speechSynthesis.resume(); } catch {}
    }

    const clean = cleanTextForSpeech(text);
    if (!clean) {
      isSpeakingRef.current = false;
      if (onEnd) onEnd();
      safeResumeWakeWord();
      return;
    }

    const utterance = new SpeechSynthesisUtterance(clean);
    utterance.rate = 1.05;
    utterance.pitch = 1.0;

    // Pick natural voice if available
    try {
      const voices = window.speechSynthesis.getVoices();
      const naturalVoice = voices.find(v => v.lang.startsWith('en') && (
        v.name.includes('Natural') || v.name.includes('Online') || v.name.includes('Guy') || v.name.includes('David') || v.name.includes('Google') || v.name.includes('Microsoft')
      ));
      if (naturalVoice) {
        utterance.voice = naturalVoice;
      }
    } catch {}

    utterance.onstart = () => {
      setCharacterState('speaking');
    };

    const handleSpeechFinish = () => {
      if (speechHeartbeatRef.current) {
        clearInterval(speechHeartbeatRef.current);
        speechHeartbeatRef.current = null;
      }
      isSpeakingRef.current = false;
      setCharacterState('idle');
      if (onEnd) onEnd();
      safeResumeWakeWord();
    };

    utterance.onend = handleSpeechFinish;
    utterance.onerror = handleSpeechFinish;

    // Keepalive heartbeat for Chromium speech synthesis
    speechHeartbeatRef.current = setInterval(() => {
      if (window.speechSynthesis.speaking) {
        if (window.speechSynthesis.paused) {
          try { window.speechSynthesis.resume(); } catch {}
        }
      } else {
        if (speechHeartbeatRef.current) {
          clearInterval(speechHeartbeatRef.current);
          speechHeartbeatRef.current = null;
        }
      }
    }, 5000);

    window.speechSynthesis.speak(utterance);
  };

  const processVoiceCommand = async (command: string) => {
    isProcessingCommandRef.current = true;
    pauseWakeWord();

    let clean = command.trim();
    // Strip leading wake words
    const STRIP_WAKE_REGEX = /^\s*(?:hey|ok|okay|hi|hello)?\s*(?:chase|goku)\s*[,!.:;]?\s*/i;
    clean = clean.replace(STRIP_WAKE_REGEX, '').trim();

    const lower = clean.toLowerCase();

    // Direct Voice Transformation Checks
    let transformedConfig: CharacterConfig | null = null;
    if (lower.includes('golden') || lower.includes('super saiyan') || lower.includes('super saiyan gold')) {
      const preset = TRANSFORMATION_PRESETS['golden'];
      if (preset) {
        transformedConfig = {
          ...characterConfig,
          ...preset,
          transformation: 'golden',
          hair: { ...characterConfig.hair, ...preset.hair },
          face: { ...characterConfig.face, ...preset.face },
          effects: { ...characterConfig.effects, ...preset.effects },
        };
        setCharacterConfig(transformedConfig);
        setCharacterState('powerup');
        api.applyCharacterToDesktop(transformedConfig).catch(console.warn);
      }
    } else if (lower.includes('blue') && (lower.includes('form') || lower.includes('energy') || lower.includes('saiyan'))) {
      const preset = TRANSFORMATION_PRESETS['blue'];
      if (preset) {
        transformedConfig = {
          ...characterConfig,
          ...preset,
          transformation: 'blue',
          hair: { ...characterConfig.hair, ...preset.hair },
          face: { ...characterConfig.face, ...preset.face },
          effects: { ...characterConfig.effects, ...preset.effects },
        };
        setCharacterConfig(transformedConfig);
        setCharacterState('powerup');
        api.applyCharacterToDesktop(transformedConfig).catch(console.warn);
      }
    } else if (lower.includes('crimson') || lower.includes('kaioken')) {
      const preset = TRANSFORMATION_PRESETS['crimson'];
      if (preset) {
        transformedConfig = {
          ...characterConfig,
          ...preset,
          transformation: 'crimson',
          hair: { ...characterConfig.hair, ...preset.hair },
          face: { ...characterConfig.face, ...preset.face },
          effects: { ...characterConfig.effects, ...preset.effects },
        };
        setCharacterConfig(transformedConfig);
        setCharacterState('powerup');
        api.applyCharacterToDesktop(transformedConfig).catch(console.warn);
      }
    } else if (lower.includes('silver') || lower.includes('ultra instinct')) {
      const preset = TRANSFORMATION_PRESETS['silver'];
      if (preset) {
        transformedConfig = {
          ...characterConfig,
          ...preset,
          transformation: 'silver',
          hair: { ...characterConfig.hair, ...preset.hair },
          face: { ...characterConfig.face, ...preset.face },
          effects: { ...characterConfig.effects, ...preset.effects },
        };
        setCharacterConfig(transformedConfig);
        setCharacterState('powerup');
        api.applyCharacterToDesktop(transformedConfig).catch(console.warn);
      }
    } else if (lower.includes('base form') || lower.includes('power down') || lower.includes('normal form')) {
      const preset = TRANSFORMATION_PRESETS['base'];
      if (preset) {
        transformedConfig = {
          ...characterConfig,
          ...preset,
          transformation: 'base',
          hair: { ...characterConfig.hair, ...preset.hair },
          face: { ...characterConfig.face, ...preset.face },
          effects: { ...characterConfig.effects, ...preset.effects },
        };
        setCharacterConfig(transformedConfig);
        setCharacterState('idle');
        api.applyCharacterToDesktop(transformedConfig).catch(console.warn);
      }
    }

    if (!clean) {
      setVoiceFeedback({
        type: 'response',
        text: "I heard 'Hey CHASE'! What can I do for you?",
        subtext: "Try: 'Open Notepad', 'Super Saiyan', 'Check my emails'..."
      });
      speakText("Hey there! What can I do for you?", () => {
        isProcessingCommandRef.current = false;
        startVoiceCommand();
      });
      return;
    }

    setVoiceFeedback({
      type: 'processing',
      text: `Processing command...`,
      subtext: `"${clean}"`
    });
    setCharacterState('thinking');
    setCurrentSpeechText(`Voice command: "${clean}"`);

    try {
      const resp = await api.chat({
        message: clean,
        model: 'qwen2.5:3b',
        temperature: 0.7,
      });

      const reply = resp.content || "Done!";
      setCurrentSpeechText(reply);

      // Record voice exchange for connected UI panels
      setLastVoiceExchange({
        user: clean,
        assistant: reply,
        tools: resp.executed_tools,
        timestamp: new Date().toLocaleTimeString(),
      });

      if (resp.executed_tools && resp.executed_tools.length > 0) {
        setCharacterState('success');
        setVoiceFeedback({
          type: 'response',
          text: `Action Completed`,
          subtext: reply
        });
      } else {
        setCharacterState('speaking');
        setVoiceFeedback({
          type: 'response',
          text: `CHASE Response`,
          subtext: reply
        });
      }

      speakText(reply, () => {
        isProcessingCommandRef.current = false;
        if (feedbackTimeoutRef.current) clearTimeout(feedbackTimeoutRef.current);
        feedbackTimeoutRef.current = setTimeout(() => {
          setVoiceFeedback(null);
        }, 3500);
        safeResumeWakeWord();
      });
    } catch (e: any) {
      setCharacterState('error');
      setVoiceFeedback({
        type: 'error',
        text: "Error executing command",
        subtext: e.message || "Failed to reach AI service"
      });
      speakText("Sorry, I ran into an issue handling that command.", () => {
        isProcessingCommandRef.current = false;
        safeResumeWakeWord();
      });
      setTimeout(() => setVoiceFeedback(null), 4000);
    }
  };

  const startVoiceCommand = () => {
    const SpeechRecognition = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    if (!SpeechRecognition) {
      alert("Speech recognition is supported in Microsoft Edge and Google Chrome.");
      return;
    }

    // Cancel TTS and pause wake-word recognizer immediately
    if (window.speechSynthesis) {
      window.speechSynthesis.cancel();
      isSpeakingRef.current = false;
    }
    pauseWakeWord();

    // Stop existing push-to-talk if running
    if (recognitionRef.current) {
      try { recognitionRef.current.abort(); } catch {}
    }

    isVoiceListeningRef.current = true;
    setIsVoiceListening(true);
    setCharacterState('listening');
    setVoiceFeedback({
      type: 'listening',
      text: "Listening for command...",
      subtext: "Say: 'Open Calculator', 'Check Emails', 'Play Believer'..."
    });

    const recognition = new SpeechRecognition();
    recognition.continuous = false;
    recognition.interimResults = true;
    recognition.lang = 'en-US';

    recognition.onstart = () => {
      isVoiceListeningRef.current = true;
      setIsVoiceListening(true);
      setCharacterState('listening');
    };

    recognition.onresult = (event: any) => {
      let interim = '';
      let final = '';

      for (let i = event.resultIndex; i < event.results.length; ++i) {
        if (event.results[i].isFinal) {
          final += event.results[i][0].transcript;
        } else {
          interim += event.results[i][0].transcript;
        }
      }

      if (interim) {
        setVoiceFeedback({
          type: 'listening',
          text: `"${interim}"`,
          subtext: "Listening..."
        });
      }

      if (final) {
        isVoiceListeningRef.current = false;
        setIsVoiceListening(false);
        try { recognition.stop(); } catch {}
        processVoiceCommand(final);
      }
    };

    recognition.onerror = (e: any) => {
      isVoiceListeningRef.current = false;
      setIsVoiceListening(false);
      setCharacterState('idle');

      if (e.error === 'no-speech') {
        setVoiceFeedback(null);
        safeResumeWakeWord();
      } else if (e.error === 'not-allowed') {
        setVoiceFeedback({
          type: 'error',
          text: "Microphone blocked",
          subtext: "Please allow microphone access in browser or system settings."
        });
        setTimeout(() => setVoiceFeedback(null), 4000);
      } else if (e.error === 'network') {
        setVoiceFeedback({
          type: 'error',
          text: "Speech Recognition Network Notice",
          subtext: "Check internet connection or type command in chat box."
        });
        setTimeout(() => setVoiceFeedback(null), 4000);
        safeResumeWakeWord();
      } else if (e.error !== 'aborted') {
        setVoiceFeedback({
          type: 'error',
          text: "Microphone notice",
          subtext: `Status: ${e.error}`
        });
        setTimeout(() => setVoiceFeedback(null), 3000);
        safeResumeWakeWord();
      } else {
        setVoiceFeedback(null);
        safeResumeWakeWord();
      }
    };

    recognition.onend = () => {
      isVoiceListeningRef.current = false;
      setIsVoiceListening(false);
      if (!isProcessingCommandRef.current && !isSpeakingRef.current) {
        safeResumeWakeWord();
      }
    };

    recognitionRef.current = recognition;
    try {
      recognition.start();
    } catch (e) {
      console.warn("Speech recognition start error:", e);
      isVoiceListeningRef.current = false;
      setIsVoiceListening(false);
      safeResumeWakeWord();
    }
  };

  const stopVoiceCommand = () => {
    isVoiceListeningRef.current = false;
    if (recognitionRef.current) {
      try { recognitionRef.current.abort(); } catch {}
    }
    setIsVoiceListening(false);
    setVoiceFeedback(null);
    setCharacterState('idle');
    safeResumeWakeWord();
  };

  // Continuous Wake Word ("Hey CHASE" / "Hey Goku") engine
  useEffect(() => {
    isWakeWordActiveRef.current = isWakeWordActive;

    if (!isWakeWordActive) {
      pauseWakeWord();
      wakeWordRecognitionRef.current = null;
      return;
    }

    const SpeechRecognition = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    if (!SpeechRecognition) return;

    let isComponentMounted = true;
    const recognizer = new SpeechRecognition();
    recognizer.continuous = true;
    recognizer.interimResults = false;
    recognizer.lang = 'en-US';

    recognizer.onresult = (event: any) => {
      for (let i = event.resultIndex; i < event.results.length; ++i) {
        const transcript = event.results[i][0].transcript.trim();
        const lower = transcript.toLowerCase();

        const WAKE_REGEX = /\b(hey\s+chase|ok\s+chase|okay\s+chase|hi\s+chase|chase|hey\s+goku|ok\s+goku|okay\s+goku|hi\s+goku|goku)\b/i;
        if (WAKE_REGEX.test(lower)) {
          // Detected wake word!
          pauseWakeWord();

          const STRIP_REGEX = /^\s*(?:hey|ok|okay|hi|hello)?\s*(?:chase|goku)\s*[,!.:;]?\s*/i;
          const cleanCommand = transcript.replace(STRIP_REGEX, '').trim();

          if (!cleanCommand) {
            setVoiceFeedback({
              type: 'listening',
              text: "I'm listening!",
              subtext: "Say: 'Open Calculator', 'Go Super Saiyan', 'Check Emails'..."
            });
            speakText("I'm listening!", () => {
              startVoiceCommand();
            });
          } else {
            processVoiceCommand(cleanCommand);
          }
          break;
        }
      }
    };

    recognizer.onerror = (err: any) => {
      if (err.error === 'not-allowed') {
        setIsWakeWordActive(false);
        isWakeWordActiveRef.current = false;
        setVoiceFeedback({
          type: 'error',
          text: "Microphone blocked",
          subtext: "Please allow microphone access in browser settings to use Wake Word."
        });
        setTimeout(() => setVoiceFeedback(null), 4000);
      }
    };

    recognizer.onend = () => {
      if (
        isComponentMounted &&
        isWakeWordActiveRef.current &&
        !isVoiceListeningRef.current &&
        !isProcessingCommandRef.current &&
        !isSpeakingRef.current
      ) {
        safeResumeWakeWord();
      }
    };

    wakeWordRecognitionRef.current = recognizer;
    try {
      recognizer.start();
    } catch {}

    return () => {
      isComponentMounted = false;
      pauseWakeWord();
    };
  }, [isWakeWordActive]);

  const toggleWakeWord = () => {
    setIsWakeWordActive((prev) => !prev);
  };

  const loadPresets = async () => {
    try {
      const data = await api.getCharacterPresets();
      setPresets(data);
      const active = data.find((p) => p.is_active);
      if (active) {
        setCharacterConfig(active.config);
      }
    } catch (e) {
      console.warn('Could not load presets from backend, using defaults:', e);
    }
  };

  const applyPreset = async (preset: CharacterPreset) => {
    setCharacterConfig(preset.config);
    try {
      await api.activatePreset(preset.id);
      await loadPresets();
    } catch (e) {
      console.warn('Preset activate error:', e);
    }
  };

  const refreshSystemStatus = async () => {
    try {
      const [statusRes, aiRes, netRes] = await Promise.allSettled([
        api.getStatus(),
        api.getAiStatus(),
        api.getNetwork()
      ]);
      if (statusRes.status === 'fulfilled') setTelemetry(statusRes.value);
      if (aiRes.status === 'fulfilled') setAiStatus(aiRes.value);
      if (netRes.status === 'fulfilled') setIsOnline(netRes.value.online);
    } catch (e) {
      console.warn('System status poll error:', e);
    }
  };

  const toggleDesktopCompanion = async () => {
    if (window.electronAPI?.toggleCompanion) {
      const next = await window.electronAPI.toggleCompanion(!isCompanionEnabled);
      setIsCompanionEnabled(next);
      if (next) {
        window.electronAPI.syncCompanion({
          config: characterConfig,
          state: characterState,
          speech: currentSpeechText,
        });
      }
    } else {
      setIsPetMode((prev) => {
        const next = !prev;
        setIsCompanionEnabled(next);
        return next;
      });
    }
  };

  // Sync character changes to Electron Desktop Companion in real-time
  useEffect(() => {
    window.electronAPI?.syncCompanion({
      config: characterConfig,
      state: characterState,
      speech: currentSpeechText,
    });
  }, [characterConfig, characterState, currentSpeechText]);

  // Check initial Electron companion status
  useEffect(() => {
    window.electronAPI?.getCompanionState?.().then((s) => {
      if (s) setIsCompanionEnabled(Boolean(s.enabled));
    }).catch(() => {});
  }, []);

  useEffect(() => {
    loadPresets();
    refreshSystemStatus();
    const interval = setInterval(refreshSystemStatus, 6000);
    return () => clearInterval(interval);
  }, []);

  return (
    <AppContext.Provider
      value={{
        activePage,
        setActivePage,
        characterConfig,
        setCharacterConfig,
        characterState,
        setCharacterState,
        presets,
        loadPresets,
        applyPreset,
        isPetMode,
        setIsPetMode,
        isCompanionEnabled,
        toggleDesktopCompanion,
        connectedAppsTab,
        setConnectedAppsTab,
        telemetry,
        aiStatus,
        isOnline,
        refreshSystemStatus,
        currentSpeechText,
        setCurrentSpeechText,

        // Voice Command State & Methods
        isVoiceListening,
        isWakeWordActive,
        voiceFeedback,
        startVoiceCommand,
        stopVoiceCommand,
        toggleWakeWord,
        speakText,
        lastVoiceExchange,
      }}
    >
      {children}
    </AppContext.Provider>
  );
};

export const useApp = () => {
  const context = useContext(AppContext);
  if (!context) throw new Error('useApp must be used within an AppProvider');
  return context;
};
