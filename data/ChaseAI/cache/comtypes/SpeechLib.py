from enum import IntEnum, IntFlag

import comtypes.gen._C866CA3A_32F7_11D2_9602_00C04F8EE628_0_5_4 as __wrapper_module__
from comtypes.gen._C866CA3A_32F7_11D2_9602_00C04F8EE628_0_5_4 import (
    ISpeechDataKey, ISpeechRecoResultTimes, DISPID_SOTCGetDataKey,
    DISPID_SGRsDynamic, SREPropertyNumChange, DISPID_SDKEnumValues,
    DISPID_SPPConfidence, SAFT8kHz16BitStereo, DISPID_SOTGetAttribute,
    DISPID_SRCEPropertyStringChange, DISPID_SVEAudioLevel,
    ISpPhoneticAlphabetConverter, SGLexical, SP_VISEME_18,
    DISPID_SRAudioInput, SECLowConfidence, DISPID_SABIBufferSize,
    DISPID_SVEStreamEnd, ISpeechAudioBufferInfo,
    DISPID_SRSNumberOfActiveRules, DISPID_SPIAudioStreamPosition,
    DISPID_SVResume, ISpRecoResult, SFTInput, DISPID_SASetState,
    SAFTGSM610_8kHzMono, SPPHRASEREPLACEMENT, SPWF_SRENGINE,
    Speech_StreamPos_RealTime, SPRST_INACTIVE_WITH_PURGE,
    DISPID_SGRsCommitAndSave, SP_VISEME_17, SpeechTokenKeyFiles,
    SpeechGrammarTagDictation, SPINTERFERENCE_LATENCY_WARNING,
    SP_VISEME_8, DISPID_SVPause, SPEI_RESERVED3, DISPID_SLWs_NewEnum,
    DISPID_SAFType, eLEXTYPE_PRIVATE13, DISPID_SPPParent,
    SVF_Emphasis, ISpeechAudio, ISpeechGrammarRules,
    SpPhraseInfoBuilder, DISPID_SVSpeak, eLEXTYPE_PRIVATE7,
    SREPropertyStringChange, SP_VISEME_11, SVP_3, DISPID_SPPsCount,
    SAFTCCITT_uLaw_8kHzStereo, SAFTCCITT_uLaw_22kHzStereo,
    SpNotifyTranslator, SAFT11kHz16BitMono, tagSPTEXTSELECTIONINFO,
    SAFT32kHz8BitMono, DISPID_SGRSAddRuleTransition,
    DISPID_SRCEAdaptation, SPRS_ACTIVE, eLEXTYPE_RESERVED7,
    SAFT44kHz16BitMono, ISpObjectWithToken, SDTProperty,
    SpSharedRecoContext, SAFTADPCM_8kHzMono, SSFMCreate, typelib_path,
    STCInprocServer, ISpNotifyTranslator, SITooFast,
    DISPID_SLPSymbolic, ISpeechGrammarRuleStateTransition,
    SPCS_DISABLED, ISpeechGrammarRuleStateTransitions,
    SPEI_HYPOTHESIS, DISPID_SVEBookmark, DISPID_SPEActualConfidence,
    DISPID_SPRsCount, ISpeechLexiconPronunciation,
    SAFTCCITT_uLaw_11kHzStereo, SAFTADPCM_11kHzStereo,
    DISPID_SOTDisplayUI, _LARGE_INTEGER, DISPID_SABIMinNotification,
    DISPID_SRGState, SAFT11kHz8BitStereo, __MIDL_IWinTypes_0009,
    STCAll, SpeechCategoryVoices, SSTTDictation, SGRSTTRule,
    DISPID_SOTCreateInstance, DISPID_SASNonBlockingIO,
    SpeechGrammarTagWildcard, SpeechCategoryRecoProfiles,
    SPWORDPRONUNCIATION, SPPS_SuppressWord, SAFTCCITT_ALaw_44kHzMono,
    WSTRING, SVP_14, SPEI_WORD_BOUNDARY, tagSPPROPERTYINFO,
    SpCompressedLexicon, DISPID_SRCRequestedUIType, SVP_17,
    SpSharedRecognizer, SAFT12kHz8BitMono, SGRSTTTextBuffer,
    DISPID_SPRuleId, HRESULT, SVP_20, SPBO_NONE,
    SpeechAudioFormatGUIDWave, DISPID_SPIElements, SVP_4,
    SDTPronunciation, ISpeechPhraseRules, SVP_19, SGDSActive,
    SRTStandard, Speech_StreamPos_Asap, SPSHT_EMAIL,
    DISPID_SWFEChannels, SGRSTTDictation, SPAS_STOP,
    SVEEndInputStream, SpVoice, SWPUnknownWordPronounceable,
    eLEXTYPE_RESERVED10, SPSLMA, DISPID_SPRText, DISPID_SLPsItem,
    SPRST_ACTIVE_ALWAYS, ISpeechVoiceStatus, DISPID_SABufferInfo,
    SGPronounciation, SPPS_Function, SDTAudio, ISpProperties,
    DISPID_SVEEnginePrivate, Library, IEnumSpObjectTokens,
    SpeechRecoProfileProperties, COMMETHOD, LONG_PTR, ISpPhraseAlt,
    SBOPause, SGRSTTWildcard, SDKLCurrentConfig, DISPID_SVEWord,
    SpeechPropertyAdaptationOn, SPPS_Unknown, SDTLexicalForm,
    SRTSMLTimeout, ISpPhrase, ISpeechXMLRecoResult, SWTAdded,
    SPWF_INPUT, DISPID_SWFEFormatTag, SREAllEvents,
    eLEXTYPE_RESERVED4, SPCT_SUB_DICTATION, SPPS_LMA, DISPID_SAStatus,
    DISPID_SLAddPronunciationByPhoneIds, SECFIgnoreWidth, SVP_2,
    DISPID_SVAudioOutput, ISpeechGrammarRule, DISPID_SPCPhoneToId,
    SAFT32kHz16BitMono, DISPID_SVSpeakCompleteEvent,
    eLEXTYPE_PRIVATE18, DISPID_SVAlertBoundary,
    DISPID_SRCEFalseRecognition, eLEXTYPE_PRIVATE19, SPRST_NUM_STATES,
    SAFTNoAssignedFormat, SRSActiveAlways, DISPID_SRRTLength,
    SPSMF_SRGS_SEMANTICINTERPRETATION_W3C, SAFTExtendedAudioFormat,
    SPAUDIOBUFFERINFO, SVF_None, SPEVENTSOURCEINFO, SVP_21,
    SP_VISEME_19, SDKLLocalMachine, DISPID_SRAudioInputStream,
    DISPID_SPAsCount, SPWP_KNOWN_WORD_PRONOUNCEABLE,
    SPEI_RECO_STATE_CHANGE, SAFT8kHz8BitStereo, DISPID_SPPs_NewEnum,
    SpeechCategoryAudioIn, DISPID_SRCAudioInInterferenceStatus,
    DISPID_SVESentenceBoundary, SGSExclusive, SPRST_ACTIVE,
    SRERecognition, DISPID_SOTSetId, DISPID_SRCEPropertyNumberChange,
    SAFTTrueSpeech_8kHz1BitMono, SPGS_DISABLED, SP_VISEME_14,
    SREFalseRecognition, DISPID_SOTGetDescription,
    DISPID_SRRecognizer, SVP_15, DISPID_SVEVoiceChange,
    ISpRecognizer3, DISPID_SGRSAddWordTransition,
    DISPID_SAFGetWaveFormatEx, DISPID_SGRsFindRule, DISPID_SLGetWords,
    DISPID_SGRClear, SPEI_UNDEFINED,
    __MIDL___MIDL_itf_sapi_0000_0020_0002, SAFTNonStandardFormat,
    SPVPRI_NORMAL, dispid, SPSHT_NotOverriden, SPSHORTCUTPAIR,
    eLEXTYPE_PRIVATE6, DISPIDSPTSI_ActiveOffset, ISpRecoGrammar,
    SpTextSelectionInformation, SREAdaptation, DISPID_SPIGrammarId,
    SRSInactive, SRATopLevel, DISPID_SWFEBlockAlign,
    SAFTCCITT_ALaw_11kHzStereo, DISPID_SPPEngineConfidence,
    eLEXTYPE_MORPHOLOGY, SVSFParseSsml, SVP_13,
    eLEXTYPE_VENDORLEXICON, SVEAudioLevel, DISPID_SOTCId,
    DISPID_SPAPhraseInfo, SAFTCCITT_ALaw_22kHzMono,
    DISPID_SVSLastStreamNumberQueued, eLEXTYPE_PRIVATE12,
    SAFTADPCM_22kHzStereo, ISpRecoContext2, DISPID_SVEViseme, SPSNoun,
    DISPID_SVIsUISupported, DISPID_SRCEInterference, DISPID_SBSWrite,
    SVP_7, SVSFNLPMask, SpInProcRecoContext, SPEI_TTS_AUDIO_LEVEL,
    STSF_AppData, SPEI_SR_AUDIO_LEVEL, SINoSignal, DISPID_SVVolume,
    SPSHORTCUTPAIRLIST, SPTEXTSELECTIONINFO, SP_VISEME_9, SRSEDone,
    DISPID_SLPType, SpObjectTokenCategory, DISPID_SFSOpen,
    DISPID_SVGetProfiles, SRESoundEnd, SPPS_RESERVED4,
    SECFEmulateResult, DISPID_SGRs_NewEnum, DISPID_SLGenerationId,
    SAFT48kHz16BitMono, SRTEmulated, SVP_0, SpeechCategoryAudioOut,
    ISpRecoContext, DISPID_SVEventInterests, DISPID_SPIEngineId,
    SVSFlagsAsync, SSSPTRelativeToStart, SVPOver, eLEXTYPE_PRIVATE3,
    DISPID_SLGetGenerationChange, DISPID_SRRGetXMLResult,
    SDTAlternates, DISPID_SPAsItem, ISpeechRecoResult2,
    DISPID_SGRsCommit, DISPID_SPPNumberOfElements, SVEPhoneme, SVP_12,
    SPSHT_Unknown, SVEStartInputStream, DISPID_SPIProperties,
    SpPhoneConverter, DISPID_SPERetainedSizeBytes, DISPID_SGRsAdd,
    ISpeechPhraseRule, SP_VISEME_4, SPGS_EXCLUSIVE,
    DISPID_SPIEnginePrivateData, _FILETIME,
    SpeechDictationTopicSpelling, ISpeechRecognizerStatus,
    SPPHRASEPROPERTY, SAFTCCITT_ALaw_8kHzMono, SPEI_RECOGNITION,
    DISPID_SRRDiscardResultInfo, SPFM_CREATE_ALWAYS, DISPID_SVStatus,
    DISPID_SRRTStreamTime, DISPID_SRSAudioStatus, DISPID_SGRSTType,
    SAFT16kHz16BitStereo, SpLexicon, DISPID_SRRSaveToMemory,
    SPSHT_OTHER, DISPID_SLGetPronunciations,
    SPRS_ACTIVE_USER_DELIMITED, DISPID_SRCResume, SPCS_ENABLED,
    DISPID_SWFESamplesPerSec, SVSFNLPSpeakPunc,
    DISPID_SRSSupportedLanguages, DISPID_SRGCmdSetRuleIdState,
    DISPID_SGRSAddSpecialTransition, DISPID_SPEAudioSizeTime,
    eLEXTYPE_PRIVATE4, SREAudioLevel, SPFM_CREATE, ISpeechRecoContext,
    DISPID_SRStatus, ISpDataKey, SpShortcut, SAFTText,
    SPEI_SR_RETAINEDAUDIO, DISPID_SRCBookmark, SPDKL_DefaultLocation,
    DISPID_SPPsItem, SpeechEngineProperties, ISpResourceManager,
    SAFT11kHz8BitMono, SPRS_ACTIVE_WITH_AUTO_PAUSE,
    ISpeechLexiconPronunciations, SVSFPurgeBeforeSpeak,
    SAFT8kHz8BitMono, DISPID_SBSRead, ISpeechRecognizer,
    DISPID_SPRNumberOfElements, eLEXTYPE_PRIVATE14,
    ISpObjectTokenCategory, IStream,
    SPINTERFERENCE_LATENCY_TRUNCATE_END, ISpeechObjectTokens,
    SAFT16kHz8BitMono, SPEI_RECO_OTHER_CONTEXT,
    SpeechCategoryAppLexicons, SWTDeleted, SAFT32kHz16BitStereo,
    DISPID_SGRAddState, DISPID_SLWLangId, DISPID_SPPId,
    DISPID_SRCEAudioLevel, SPVPRI_OVER, SpeechTokenIdUserLexicon,
    DISPID_SASState, eLEXTYPE_PRIVATE9, SAFT12kHz8BitStereo, SVP_8,
    DISPID_SRCPause, DISPID_SRGCmdLoadFromObject, SPSERIALIZEDRESULT,
    DISPID_SVSRunningState, ISpRecognizer2, SPSSuppressWord,
    DISPID_SPEs_NewEnum, DISPID_SVEPhoneme, SPFM_NUM_MODES,
    DISPID_SRGSetTextSelection, eLEXTYPE_PRIVATE1, SVP_1,
    DISPID_SRSClsidEngine, STSF_CommonAppData,
    SAFTCCITT_ALaw_44kHzStereo, SVSFIsFilename,
    DISPID_SRCEventInterests, SpeechVoiceCategoryTTSRate,
    SAFTADPCM_11kHzMono, SITooLoud, SAFT24kHz16BitMono, SPEI_VISEME,
    DISPID_SRDisplayUI, DISPID_SPAs_NewEnum, SITooQuiet, ISpStream,
    DISPID_SVSpeakStream, DISPID_SMSALineId, SPINTERFERENCE_TOOQUIET,
    SRADynamic, DISPID_SDKGetlongValue, DISPID_SPIGetText,
    ISpeechRecoResultDispatch, SPAS_RUN, DISPID_SDKSetLongValue,
    DISPID_SRCEEnginePrivate, SSSPTRelativeToEnd,
    SpeechAudioFormatGUIDText, DISPID_SPERequiredConfidence,
    DISPID_SRCERecognizerStateChange, SpeechPropertyResourceUsage,
    SPEI_MAX_SR, SRERecoOtherContext, DISPID_SRCESoundEnd,
    SPAUDIOSTATUS, DISPID_SPERetainedStreamOffset, SSTTTextBuffer,
    DISPID_SPISaveToMemory, DISPID_SVSLastBookmark, SREStreamStart,
    eLEXTYPE_PRIVATE20, SPPS_NotOverriden, ISpeechWaveFormatEx,
    DISPID_SRGRules, DISPID_SPIRetainedSizeBytes, ISpSerializeState,
    ISpeechObjectTokenCategory, DISPID_SLAddPronunciation,
    DISPID_SPRuleName, IInternetSecurityManager, SPSMF_UPS,
    DISPID_SPPName, SpeechGrammarTagUnlimitedDictation,
    DISPID_SBSFormat, SAFTCCITT_uLaw_44kHzMono, SpeechAllElements,
    ISpObjectToken, STSF_FlagCreate, DISPID_SOTCSetId,
    DISPID_SRGDictationUnload, SREHypothesis,
    DISPID_SRSCurrentStreamPosition, DISPID_SPIReplacements,
    DISPID_SPRuleConfidence, SPINTERFERENCE_LATENCY_TRUNCATE_BEGIN,
    SVP_6, DISPID_SLWPronunciations, SPFM_OPEN_READONLY,
    DISPID_SVSInputWordLength, SDA_Two_Trailing_Spaces, SP_VISEME_5,
    SpMemoryStream, SDTAll, DISPID_SRIsUISupported, SGSDisabled,
    DISPID_SPEEngineConfidence, helpstring, DISPID_SRCRecognizer,
    ISpeechLexicon, SpWaveFormatEx, DISPID_SOTRemoveStorageFileName,
    ISpeechRecoResult, DISPID_SRCERequestUI, SPFM_OPEN_READWRITE,
    UINT_PTR, SVEPrivate, SPSMF_SRGS_SAPIPROPERTIES, eWORDTYPE_ADDED,
    SPPHRASERULE, SRAInterpreter, DISPID_SRCEBookmark,
    eLEXTYPE_PRIVATE15, SPEI_RESERVED6, SAFTGSM610_44kHzMono,
    SPEI_FALSE_RECOGNITION, SPPHRASEELEMENT, DISPID_SGRSTText,
    IServiceProvider, SWPKnownWordPronounceable, SGDSInactive,
    eLEXTYPE_LETTERTOSOUND, ISpeechPhraseAlternate, SPVOICESTATUS,
    ISpPhoneConverter, SpeechCategoryPhoneConverters, SP_VISEME_3,
    SPRECOCONTEXTSTATUS, SpUnCompressedLexicon,
    SPWP_UNKNOWN_WORD_PRONOUNCEABLE, DISPID_SDKSetBinaryValue,
    DISPID_SPEAudioStreamOffset, SpMMAudioOut,
    DISPID_SPEDisplayAttributes, SP_VISEME_6, eLEXTYPE_RESERVED6,
    DISPID_SPRsItem, SSFMOpenForRead, DISPID_SRGSetWordSequenceData,
    DISPID_SPRs_NewEnum, DISPID_SPIAudioSizeTime, SPSModifier,
    SPEI_SOUND_START, SVEViseme, SPRECORESULTTIMES, STCInprocHandler,
    DISPIDSPTSI_ActiveLength, SPSEMANTICERRORINFO, DISPID_SAFGuid,
    SpeechCategoryRecognizers, DISPID_SRGRecoContext, SPSFunction,
    SVSFVoiceMask, SRSActive, DISPID_SRCRetainedAudio,
    DISPID_SPEAudioTimeOffset, ULONG_PTR, DISPID_SRGId,
    DISPID_SRCVoicePurgeEvent, SPDKL_CurrentConfig, GUID,
    DISPID_SPELexicalForm, DISPID_SGRSTs_NewEnum, DISPID_SGRSTWeight,
    DISPID_SVSInputSentenceLength, DISPID_SLWType, SRAImport,
    DISPID_SASFreeBufferSpace, DISPID_SPPValue, DISPID_SMSGetData,
    SAFT8kHz16BitMono, DISPID_SCSBaseStream, SVSFParseSapi,
    SGRSTTWord, DISPID_SGRName,
    DISPID_SLRemovePronunciationByPhoneIds, SDKLCurrentUser,
    DISPID_SRCCreateResultFromMemory, SpeechTokenKeyUI,
    DISPID_SRGCmdLoadFromProprietaryGrammar, ISpeechPhraseProperty,
    SPEI_REQUEST_UI, SPEI_RESERVED2, DISPID_SLWWord, SLODynamic,
    SBONone, SDTDisplayText,
    DISPID_SVAllowAudioOuputFormatChangesOnNextSet, SPEI_VOICE_CHANGE,
    SGDSActiveUserDelimited, ISpeechAudioStatus, DISPID_SGRsCount,
    DISPID_SPIRule, DISPID_SRIsShared, ISpeechLexiconWord,
    DISPID_SRSCurrentStreamNumber, SPEI_END_SR_STREAM,
    SRADefaultToActive, SP_VISEME_10, DISPID_SMSSetData, SPAR_Medium,
    ISpAudio, DISPID_SPPFirstElement,
    SpeechPropertyHighConfidenceThreshold, SPEI_RESERVED1,
    eLEXTYPE_USER_SHORTCUT, DISPID_SRRRecoContext, SREBookmark,
    DISPID_SRSetPropertyNumber, DISPID_SRRAlternates, SPLO_DYNAMIC,
    DISPID_SGRSTransitions, SVSFParseAutodetect, SAFT22kHz16BitMono,
    SAFTCCITT_uLaw_22kHzMono, SVEVoiceChange, DISPID_SADefaultFormat,
    DISPID_SVGetVoices, DISPID_SPRDisplayAttributes,
    SPXRO_Alternates_SML, DISPID_SOTsItem, DISPID_SGRInitialState,
    DISPID_SPPChildren, SRARoot, SP_VISEME_16,
    SAFTCCITT_uLaw_8kHzMono, SAFTCCITT_ALaw_8kHzStereo,
    DISPID_SGRsItem, SpeechPropertyLowConfidenceThreshold,
    SP_VISEME_7, DISPID_SLPPhoneIds, DISPID_SRCCreateGrammar,
    SAFT22kHz8BitMono, SGDisplay, SVSFIsNotXML,
    DISPID_SRGCmdSetRuleState, SPSInterjection, ISpeechVoice,
    SpCustomStream, SAFT24kHz8BitMono,
    DISPID_SPPBRestorePhraseFromMemory, DISPID_SRState,
    DISPID_SVGetAudioInputs, ISpRecoCategory, DISPID_SRGCommit,
    DISPID_SVSyncronousSpeakTimeout, SPEI_SOUND_END, ISpRecoGrammar2,
    SECNormalConfidence, IEnumString, SVP_11, SREStateChange,
    DISPID_SVSInputSentencePosition, _lcid,
    DISPID_SPANumberOfElementsInResult, DISPID_SOTGetStorageFileName,
    DISPID_SRCRetainedAudioFormat, SPDKL_CurrentUser,
    SAFT24kHz8BitStereo, SRTExtendableParse, SPEVENT, CoClass,
    SDA_One_Trailing_Space, SPAS_CLOSED, DISPID_SPEAudioSizeBytes,
    SVP_16, SAFT44kHz8BitMono, DISPID_SRGetRecognizers,
    DISPID_SOTCategory, SPEI_PHRASE_START, STCLocalServer,
    DISPID_SVEStreamStart, DISPID_SPIGetDisplayAttributes,
    DISPID_SOTIsUISupported, DISPID_SRRTTickCount,
    DISPID_SPEPronunciation, SPEI_END_INPUT_STREAM, SECFDefault,
    SAFT11kHz16BitStereo, SVSFParseMask, DISPID_SOTId, SFTSREngine,
    ISpeechMMSysAudio, DISPID_SLPLangId,
    DISPID_SASCurrentSeekPosition, SpeechAudioVolume, SVEBookmark,
    DISPID_SOTs_NewEnum, SPCT_DICTATION, SP_VISEME_2, wireHWND,
    DISPID_SRCERecognition, DISPID_SRCEStartStream, SPXRO_SML,
    ISpeechPhraseAlternates, STSF_LocalAppData, DISPID_SGRSTsItem,
    SpeechPropertyComplexResponseSpeed, SAFT48kHz8BitStereo,
    SGDSActiveWithAutoPause, SDTRule, SPINTERFERENCE_NONE,
    eLEXTYPE_USER, DISPID_SPARecoResult, DISPID_SRCEPhraseStart,
    SLOStatic, SPPS_RESERVED2, SPEI_SR_PRIVATE, SpMMAudioEnum,
    _ISpeechVoiceEvents, SPWT_LEXICAL, BSTR, DISPID_SGRSTPropertyId,
    ISpeechGrammarRuleState, DISPID_SOTMatchesAttributes,
    ISpeechPhraseReplacements, SREPrivate, SINoise,
    SPEI_START_INPUT_STREAM, SpStream, SAFT24kHz16BitStereo,
    SPPS_Verb, Speech_Max_Pron_Length, SRTAutopause,
    DISPID_SVDisplayUI, SPLO_STATIC, DISPID_SDKGetBinaryValue,
    SECFNoSpecialChars, DISPID_SRSetPropertyString,
    DISPID_SLPPartOfSpeech, DISPID_SPRuleNumberOfElements, SPSVerb,
    ISpNotifySource, ISpShortcut, DISPID_SPRuleChildren,
    ISpeechPhoneConverter, DISPID_SLPsCount,
    SAFTCCITT_uLaw_44kHzStereo, SVSFPersistXML, DISPID_SMSADeviceId,
    SPRST_INACTIVE, SPRECOGNIZERSTATUS, DISPID_SGRSTPropertyName,
    DISPID_SLWsItem, SPRS_INACTIVE, SpPhoneticAlphabetConverter,
    ISpStreamFormatConverter, SPINTERFERENCE_TOOFAST, SPBO_TIME_UNITS,
    SpObjectToken, Speech_Max_Word_Length,
    DISPID_SREmulateRecognition, SVSFUnusedFlags,
    DISPIDSPTSI_SelectionOffset, SAFTCCITT_ALaw_22kHzStereo,
    SPSMF_SRGS_SEMANTICINTERPRETATION_MS, SRCS_Disabled,
    SAFTADPCM_44kHzStereo, SLTUser, DISPID_SPEDisplayText,
    SPEI_PROPERTY_NUM_CHANGE,
    DISPID_SRAllowAudioInputFormatChangesOnNextSet,
    DISPID_SVSPhonemeId, DISPID_SAEventHandle, SPBO_PAUSE,
    DISPID_SPRuleParent, DISPID_SABufferNotifySize,
    ISpeechPhraseElement, DISPID_SPIStartTime,
    DISPID_SRGCmdLoadFromFile, DISPID_SPACommit, SPCT_SLEEP,
    WAVEFORMATEX, ISpeechAudioFormat, eLEXTYPE_PRIVATE8,
    DISPID_SOTRemove, ISpeechTextSelectionInformation,
    SAFT44kHz16BitStereo, SVP_18, SAFT16kHz16BitMono,
    SpeechRegistryLocalMachineRoot, ISpeechFileStream,
    DISPID_SPRulesItem, SP_VISEME_1, SAFTDefault, SpeechMicTraining,
    SAFT22kHz8BitStereo, DISPID_SPCLangId, ISpeechPhraseProperties,
    SPEI_SENTENCE_BOUNDARY, DISPID_SRCEEndStream, SAFTADPCM_22kHzMono,
    SpStreamFormatConverter, SpeechAddRemoveWord, SP_VISEME_15,
    VARIANT_BOOL, SPDKL_LocalMachine, SPGS_ENABLED,
    DISPID_SDKCreateKey, SSSPTRelativeToCurrentPosition,
    eLEXTYPE_PRIVATE16, ISpeechPhraseInfo, DISPID_SWFEBitsPerSample,
    DISPID_SRProfile, SPEI_SR_BOOKMARK, SpMMAudioIn,
    SpResourceManager, SVSFDefault, DISPID_SRGIsPronounceable,
    SRTReSent, SpeechVoiceSkipTypeSentence, SpInprocRecognizer,
    SPSMF_SAPI_PROPERTIES, DISPID_SRCreateRecoContext,
    DISPIDSPTSI_SelectionLength, eWORDTYPE_DELETED,
    DISPID_SDKEnumKeys, DISPID_SPRules_NewEnum,
    DISPID_SVGetAudioOutputs, SRERequestUI, SpNullPhoneConverter,
    DISPID_SVPriority, SPWP_UNKNOWN_WORD_UNPRONOUNCEABLE,
    DISPID_SPRFirstElement, DISPID_SRCCmdMaxAlternates, SPVPRI_ALERT,
    SPEI_ADAPTATION, SVP_5, SPCT_SUB_COMMAND,
    _ISpeechRecoContextEvents, ISpGrammarBuilder,
    DISPID_SVSLastBookmarkId, DISPID_SWFEAvgBytesPerSec,
    DISPID_SRGetFormat, SPWORDLIST, SP_VISEME_20, DISPID_SDKDeleteKey,
    SPBINARYGRAMMAR, DISPID_SRAllowVoiceFormatMatchingOnNextSet,
    SASPause, SREInterference, SECFIgnoreKanaType, ISpLexicon,
    SPINTERFERENCE_TOOLOUD, SAFTCCITT_uLaw_11kHzMono,
    DISPID_SDKGetStringValue, SPPS_RESERVED3, DISPID_SVRate,
    _check_version, SPWT_DISPLAY, eLEXTYPE_PRIVATE10, SP_VISEME_21,
    DISPID_SOTsCount, DISPID_SPRuleEngineConfidence,
    DISPID_SRGetPropertyString, SECHighConfidence,
    DISPID_SRGDictationSetState, ISpEventSource, SPCT_COMMAND,
    DISPID_SPEsItem, DISPID_SPEsCount, DISPID_SVSVisemeId,
    DISPID_SVSLastResult, SAFTCCITT_ALaw_11kHzMono,
    DISPID_SRRPhraseInfo, DISPID_SLWsCount, DISPID_SDKDeleteValue,
    SSTTWildcard, SPAR_Unknown, SPEI_TTS_PRIVATE,
    DISPID_SPIAudioSizeBytes, SRCS_Enabled, DISPMETHOD,
    SAFTADPCM_8kHzStereo, SAFTGSM610_22kHzMono, DISPID_SOTDataKey,
    SVEAllEvents, ISequentialStream, DISPID_SVSInputWordPosition,
    ISpeechCustomStream, _RemotableHandle, SVPAlert,
    ISpeechResourceLoader, DISPID_SRCEHypothesis, SAFT48kHz8BitMono,
    SDA_Consume_Leading_Spaces, DISPID_SRCState, SPEI_MIN_TTS,
    DISPID_SFSClose, SAFT32kHz8BitStereo, SPAR_High,
    DISPID_SRRTOffsetFromStart, DISPID_SPILanguageId, SREStreamEnd,
    SRAORetainAudio, DISPID_SGRSTRule, eLEXTYPE_PRIVATE2, SVPNormal,
    DISPID_SRCVoice, DISPID_SVWaitUntilDone, SPPS_Noun,
    SPEI_TTS_BOOKMARK, DISPID_SGRSRule, DISPID_SGRSTNextState,
    SAFT44kHz8BitStereo, DISPID_SRRGetXMLErrorInfo,
    SPEI_PROPERTY_STRING_CHANGE, SPEI_RESERVED5, SAFT48kHz16BitStereo,
    ISpPhoneticAlphabetSelection, eLEXTYPE_PRIVATE11, STCRemoteServer,
    DISPID_SOTCDefault, DISPID_SRGDictationLoad,
    DISPID_SRGetPropertyNumber, SGRSTTEpsilon, SP_VISEME_0,
    DISPID_SLPs_NewEnum, SSFMOpenReadWrite, SpFileStream,
    eLEXTYPE_RESERVED9, SPEI_START_SR_STREAM,
    DISPID_SOTCEnumerateTokens, SPPS_Modifier, DISPID_SPRulesCount,
    DISPID_SDKOpenKey, SVEWordBoundary, ISpeechPhraseInfoBuilder,
    SAFT22kHz16BitStereo, SWPUnknownWordUnpronounceable,
    eLEXTYPE_PRIVATE5, IUnknown, SAFTGSM610_11kHzMono,
    SGLexicalNoSpecialChars, DISPID_SVAudioOutputStream, SLTApp,
    SP_VISEME_12, eLEXTYPE_RESERVED8, SPAR_Low, DISPID_SGRAddResource,
    DISPID_SRGCmdLoadFromResource, ISpeechLexiconWords,
    DISPID_SRGReset, SpeechTokenKeyAttributes,
    DISPID_SRRSetTextFeedback, SPWT_LEXICAL_NO_SPECIAL_CHARS,
    DISPID_SRRSpeakAudio, SpAudioFormat, DISPID_SRGCmdLoadFromMemory,
    SASRun, SPEI_INTERFERENCE, DISPID_SAFSetWaveFormatEx,
    SREPhraseStart, SpeechTokenValueCLSID, SPINTERFERENCE_NOSIGNAL,
    SRAExport, SVP_9, DISPID_SPAStartElementInResult,
    SVESentenceBoundary, __MIDL___MIDL_itf_sapi_0000_0020_0001,
    DISPID_SRRAudioFormat, ISpeechPhraseReplacement,
    SpeechPropertyResponseSpeed, DISPID_SVVoice, ISpStreamFormat,
    DISPID_SGRAttributes, SRSEIsSpeaking, ISpeechPhraseElements,
    DISPID_SLRemovePronunciation, tagSTATSTG, SASClosed,
    DISPID_SBSSeek, DISPID_SASCurrentDevicePosition, ISpVoice,
    SPWT_PRONUNCIATION, DISPID_SVSkip, ISpeechRecoGrammar,
    DISPID_SVSCurrentStreamNumber, SAFT12kHz16BitStereo, eLEXTYPE_APP,
    SPPS_Noncontent, DISPID_SMSAMMHandle, SPAO_NONE,
    DISPID_SPCIdToPhone, SRAONone, SPINTERFERENCE_NOISE,
    SSFMCreateForWrite, SPPS_RESERVED1, SPWORDPRONUNCIATIONLIST,
    ISpXMLRecoResult, SPPROPERTYINFO, SPEI_PHONEME, DISPID_SGRId,
    SPEI_MAX_TTS, SECFIgnoreCase, SAFT12kHz16BitMono, SITooSlow,
    SPPS_Interjection, SPEI_MIN_SR, SPBO_AHEAD, SPSERIALIZEDPHRASE,
    SPPHRASE, DISPID_SRRTimes, eLEXTYPE_PRIVATE17, ISpMMSysAudio,
    DISPID_SRRAudio, SDA_No_Trailing_Space,
    SpeechPropertyNormalConfidenceThreshold,
    DISPID_SRCERecognitionForOtherContext, VARIANT, SPSUnknown,
    DISPID_SGRSTPropertyValue, SpeechUserTraining,
    SPEI_ACTIVE_CATEGORY_CHANGED, _ULARGE_INTEGER,
    DISPID_SRCESoundStart, SVSFIsXML, SPRULE, SDTReplacement,
    IInternetSecurityMgrSite, ISpeechMemoryStream, ISpeechObjectToken,
    SRSInactiveWithPurge, SP_VISEME_13, ISpNotifySink,
    DISPID_SWFEExtraData, SPAS_PAUSE, SVP_10, DISPID_SABIEventBias,
    SRESoundStart, SPSNotOverriden, SAFTADPCM_44kHzMono,
    SpeechRegistryUserRoot, DISPID_SGRSTsCount, SPAO_RETAIN_AUDIO,
    DISPID_SAVolume, DISPID_SRCSetAdaptationData, SGSEnabled,
    SVF_Stressed, SAFT16kHz8BitStereo, SPINTERFERENCE_TOOSLOW,
    SASStop, DISPID_SPRuleFirstElement, SDKLDefaultLocation,
    SpeechAudioProperties, Speech_Default_Weight,
    DISPID_SDKSetStringValue, SINone, ISpEventSink, ISpRecognizer,
    ISpeechBaseStream, SPWORD
)


class SpeechStreamSeekPositionType(IntFlag):
    SSSPTRelativeToStart = 0
    SSSPTRelativeToCurrentPosition = 1
    SSSPTRelativeToEnd = 2


class SpeechStreamFileMode(IntFlag):
    SSFMOpenForRead = 0
    SSFMOpenReadWrite = 1
    SSFMCreate = 2
    SSFMCreateForWrite = 3


class SpeechVoiceSpeakFlags(IntEnum):
    SVSFDefault = 0
    SVSFlagsAsync = 1
    SVSFPurgeBeforeSpeak = 2
    SVSFIsFilename = 4
    SVSFIsXML = 8
    SVSFIsNotXML = 16
    SVSFPersistXML = 32
    SVSFNLPSpeakPunc = 64
    SVSFParseSapi = 128
    SVSFParseSsml = 256
    SVSFParseAutodetect = 0
    SVSFNLPMask = 64
    SVSFParseMask = 384
    SVSFVoiceMask = 511
    SVSFUnusedFlags = -512


class DISPID_SpeechDataKey(IntFlag):
    DISPID_SDKSetBinaryValue = 1
    DISPID_SDKGetBinaryValue = 2
    DISPID_SDKSetStringValue = 3
    DISPID_SDKGetStringValue = 4
    DISPID_SDKSetLongValue = 5
    DISPID_SDKGetlongValue = 6
    DISPID_SDKOpenKey = 7
    DISPID_SDKCreateKey = 8
    DISPID_SDKDeleteKey = 9
    DISPID_SDKDeleteValue = 10
    DISPID_SDKEnumKeys = 11
    DISPID_SDKEnumValues = 12


class DISPID_SpeechObjectToken(IntFlag):
    DISPID_SOTId = 1
    DISPID_SOTDataKey = 2
    DISPID_SOTCategory = 3
    DISPID_SOTGetDescription = 4
    DISPID_SOTSetId = 5
    DISPID_SOTGetAttribute = 6
    DISPID_SOTCreateInstance = 7
    DISPID_SOTRemove = 8
    DISPID_SOTGetStorageFileName = 9
    DISPID_SOTRemoveStorageFileName = 10
    DISPID_SOTIsUISupported = 11
    DISPID_SOTDisplayUI = 12
    DISPID_SOTMatchesAttributes = 13


class DISPID_SpeechObjectTokens(IntEnum):
    DISPID_SOTsCount = 1
    DISPID_SOTsItem = 0
    DISPID_SOTs_NewEnum = -4


class SpeechVisemeFeature(IntFlag):
    SVF_None = 0
    SVF_Stressed = 1
    SVF_Emphasis = 2


class DISPID_SpeechObjectTokenCategory(IntFlag):
    DISPID_SOTCId = 1
    DISPID_SOTCDefault = 2
    DISPID_SOTCSetId = 3
    DISPID_SOTCGetDataKey = 4
    DISPID_SOTCEnumerateTokens = 5


class DISPID_SpeechAudioFormat(IntFlag):
    DISPID_SAFType = 1
    DISPID_SAFGuid = 2
    DISPID_SAFGetWaveFormatEx = 3
    DISPID_SAFSetWaveFormatEx = 4


class DISPID_SpeechBaseStream(IntFlag):
    DISPID_SBSFormat = 1
    DISPID_SBSRead = 2
    DISPID_SBSWrite = 3
    DISPID_SBSSeek = 4


class DISPID_SpeechAudio(IntFlag):
    DISPID_SAStatus = 200
    DISPID_SABufferInfo = 201
    DISPID_SADefaultFormat = 202
    DISPID_SAVolume = 203
    DISPID_SABufferNotifySize = 204
    DISPID_SAEventHandle = 205
    DISPID_SASetState = 206


class DISPID_SpeechMMSysAudio(IntFlag):
    DISPID_SMSADeviceId = 300
    DISPID_SMSALineId = 301
    DISPID_SMSAMMHandle = 302


class _SPAUDIOSTATE(IntFlag):
    SPAS_CLOSED = 0
    SPAS_STOP = 1
    SPAS_PAUSE = 2
    SPAS_RUN = 3


class DISPID_SpeechFileStream(IntFlag):
    DISPID_SFSOpen = 100
    DISPID_SFSClose = 101


class DISPID_SpeechCustomStream(IntFlag):
    DISPID_SCSBaseStream = 100


class DISPID_SpeechMemoryStream(IntFlag):
    DISPID_SMSSetData = 100
    DISPID_SMSGetData = 101


class DISPID_SpeechAudioStatus(IntFlag):
    DISPID_SASFreeBufferSpace = 1
    DISPID_SASNonBlockingIO = 2
    DISPID_SASState = 3
    DISPID_SASCurrentSeekPosition = 4
    DISPID_SASCurrentDevicePosition = 5


class DISPID_SpeechAudioBufferInfo(IntFlag):
    DISPID_SABIMinNotification = 1
    DISPID_SABIBufferSize = 2
    DISPID_SABIEventBias = 3


class DISPID_SpeechWaveFormatEx(IntFlag):
    DISPID_SWFEFormatTag = 1
    DISPID_SWFEChannels = 2
    DISPID_SWFESamplesPerSec = 3
    DISPID_SWFEAvgBytesPerSec = 4
    DISPID_SWFEBlockAlign = 5
    DISPID_SWFEBitsPerSample = 6
    DISPID_SWFEExtraData = 7


class DISPID_SpeechVoice(IntFlag):
    DISPID_SVStatus = 1
    DISPID_SVVoice = 2
    DISPID_SVAudioOutput = 3
    DISPID_SVAudioOutputStream = 4
    DISPID_SVRate = 5
    DISPID_SVVolume = 6
    DISPID_SVAllowAudioOuputFormatChangesOnNextSet = 7
    DISPID_SVEventInterests = 8
    DISPID_SVPriority = 9
    DISPID_SVAlertBoundary = 10
    DISPID_SVSyncronousSpeakTimeout = 11
    DISPID_SVSpeak = 12
    DISPID_SVSpeakStream = 13
    DISPID_SVPause = 14
    DISPID_SVResume = 15
    DISPID_SVSkip = 16
    DISPID_SVGetVoices = 17
    DISPID_SVGetAudioOutputs = 18
    DISPID_SVWaitUntilDone = 19
    DISPID_SVSpeakCompleteEvent = 20
    DISPID_SVIsUISupported = 21
    DISPID_SVDisplayUI = 22


class SpeechAudioState(IntFlag):
    SASClosed = 0
    SASStop = 1
    SASPause = 2
    SASRun = 3


class DISPID_SpeechVoiceStatus(IntFlag):
    DISPID_SVSCurrentStreamNumber = 1
    DISPID_SVSLastStreamNumberQueued = 2
    DISPID_SVSLastResult = 3
    DISPID_SVSRunningState = 4
    DISPID_SVSInputWordPosition = 5
    DISPID_SVSInputWordLength = 6
    DISPID_SVSInputSentencePosition = 7
    DISPID_SVSInputSentenceLength = 8
    DISPID_SVSLastBookmark = 9
    DISPID_SVSLastBookmarkId = 10
    DISPID_SVSPhonemeId = 11
    DISPID_SVSVisemeId = 12


class DISPID_SpeechVoiceEvent(IntFlag):
    DISPID_SVEStreamStart = 1
    DISPID_SVEStreamEnd = 2
    DISPID_SVEVoiceChange = 3
    DISPID_SVEBookmark = 4
    DISPID_SVEWord = 5
    DISPID_SVEPhoneme = 6
    DISPID_SVESentenceBoundary = 7
    DISPID_SVEViseme = 8
    DISPID_SVEAudioLevel = 9
    DISPID_SVEEnginePrivate = 10


class DISPID_SpeechRecognizer(IntFlag):
    DISPID_SRRecognizer = 1
    DISPID_SRAllowAudioInputFormatChangesOnNextSet = 2
    DISPID_SRAudioInput = 3
    DISPID_SRAudioInputStream = 4
    DISPID_SRIsShared = 5
    DISPID_SRState = 6
    DISPID_SRStatus = 7
    DISPID_SRProfile = 8
    DISPID_SREmulateRecognition = 9
    DISPID_SRCreateRecoContext = 10
    DISPID_SRGetFormat = 11
    DISPID_SRSetPropertyNumber = 12
    DISPID_SRGetPropertyNumber = 13
    DISPID_SRSetPropertyString = 14
    DISPID_SRGetPropertyString = 15
    DISPID_SRIsUISupported = 16
    DISPID_SRDisplayUI = 17
    DISPID_SRGetRecognizers = 18
    DISPID_SVGetAudioInputs = 19
    DISPID_SVGetProfiles = 20


class SpeechEmulationCompareFlags(IntFlag):
    SECFIgnoreCase = 1
    SECFIgnoreKanaType = 65536
    SECFIgnoreWidth = 131072
    SECFNoSpecialChars = 536870912
    SECFEmulateResult = 1073741824
    SECFDefault = 196609


class DISPID_SpeechRecognizerStatus(IntFlag):
    DISPID_SRSAudioStatus = 1
    DISPID_SRSCurrentStreamPosition = 2
    DISPID_SRSCurrentStreamNumber = 3
    DISPID_SRSNumberOfActiveRules = 4
    DISPID_SRSClsidEngine = 5
    DISPID_SRSSupportedLanguages = 6


class DISPID_SpeechRecoContext(IntFlag):
    DISPID_SRCRecognizer = 1
    DISPID_SRCAudioInInterferenceStatus = 2
    DISPID_SRCRequestedUIType = 3
    DISPID_SRCVoice = 4
    DISPID_SRAllowVoiceFormatMatchingOnNextSet = 5
    DISPID_SRCVoicePurgeEvent = 6
    DISPID_SRCEventInterests = 7
    DISPID_SRCCmdMaxAlternates = 8
    DISPID_SRCState = 9
    DISPID_SRCRetainedAudio = 10
    DISPID_SRCRetainedAudioFormat = 11
    DISPID_SRCPause = 12
    DISPID_SRCResume = 13
    DISPID_SRCCreateGrammar = 14
    DISPID_SRCCreateResultFromMemory = 15
    DISPID_SRCBookmark = 16
    DISPID_SRCSetAdaptationData = 17


class DISPIDSPRG(IntFlag):
    DISPID_SRGId = 1
    DISPID_SRGRecoContext = 2
    DISPID_SRGState = 3
    DISPID_SRGRules = 4
    DISPID_SRGReset = 5
    DISPID_SRGCommit = 6
    DISPID_SRGCmdLoadFromFile = 7
    DISPID_SRGCmdLoadFromObject = 8
    DISPID_SRGCmdLoadFromResource = 9
    DISPID_SRGCmdLoadFromMemory = 10
    DISPID_SRGCmdLoadFromProprietaryGrammar = 11
    DISPID_SRGCmdSetRuleState = 12
    DISPID_SRGCmdSetRuleIdState = 13
    DISPID_SRGDictationLoad = 14
    DISPID_SRGDictationUnload = 15
    DISPID_SRGDictationSetState = 16
    DISPID_SRGSetWordSequenceData = 17
    DISPID_SRGSetTextSelection = 18
    DISPID_SRGIsPronounceable = 19


class SpeechInterference(IntFlag):
    SINone = 0
    SINoise = 1
    SINoSignal = 2
    SITooLoud = 3
    SITooQuiet = 4
    SITooFast = 5
    SITooSlow = 6


class DISPID_SpeechRecoContextEvents(IntFlag):
    DISPID_SRCEStartStream = 1
    DISPID_SRCEEndStream = 2
    DISPID_SRCEBookmark = 3
    DISPID_SRCESoundStart = 4
    DISPID_SRCESoundEnd = 5
    DISPID_SRCEPhraseStart = 6
    DISPID_SRCERecognition = 7
    DISPID_SRCEHypothesis = 8
    DISPID_SRCEPropertyNumberChange = 9
    DISPID_SRCEPropertyStringChange = 10
    DISPID_SRCEFalseRecognition = 11
    DISPID_SRCEInterference = 12
    DISPID_SRCERequestUI = 13
    DISPID_SRCERecognizerStateChange = 14
    DISPID_SRCEAdaptation = 15
    DISPID_SRCERecognitionForOtherContext = 16
    DISPID_SRCEAudioLevel = 17
    DISPID_SRCEEnginePrivate = 18


class SpeechLoadOption(IntFlag):
    SLOStatic = 0
    SLODynamic = 1


class DISPID_SpeechGrammarRule(IntFlag):
    DISPID_SGRAttributes = 1
    DISPID_SGRInitialState = 2
    DISPID_SGRName = 3
    DISPID_SGRId = 4
    DISPID_SGRClear = 5
    DISPID_SGRAddResource = 6
    DISPID_SGRAddState = 7


class DISPID_SpeechGrammarRules(IntEnum):
    DISPID_SGRsCount = 1
    DISPID_SGRsDynamic = 2
    DISPID_SGRsAdd = 3
    DISPID_SGRsCommit = 4
    DISPID_SGRsCommitAndSave = 5
    DISPID_SGRsFindRule = 6
    DISPID_SGRsItem = 0
    DISPID_SGRs_NewEnum = -4


class DISPID_SpeechGrammarRuleState(IntFlag):
    DISPID_SGRSRule = 1
    DISPID_SGRSTransitions = 2
    DISPID_SGRSAddWordTransition = 3
    DISPID_SGRSAddRuleTransition = 4
    DISPID_SGRSAddSpecialTransition = 5


class DISPID_SpeechGrammarRuleStateTransitions(IntEnum):
    DISPID_SGRSTsCount = 1
    DISPID_SGRSTsItem = 0
    DISPID_SGRSTs_NewEnum = -4


class SpeechVisemeType(IntFlag):
    SVP_0 = 0
    SVP_1 = 1
    SVP_2 = 2
    SVP_3 = 3
    SVP_4 = 4
    SVP_5 = 5
    SVP_6 = 6
    SVP_7 = 7
    SVP_8 = 8
    SVP_9 = 9
    SVP_10 = 10
    SVP_11 = 11
    SVP_12 = 12
    SVP_13 = 13
    SVP_14 = 14
    SVP_15 = 15
    SVP_16 = 16
    SVP_17 = 17
    SVP_18 = 18
    SVP_19 = 19
    SVP_20 = 20
    SVP_21 = 21


class DISPID_SpeechGrammarRuleStateTransition(IntFlag):
    DISPID_SGRSTType = 1
    DISPID_SGRSTText = 2
    DISPID_SGRSTRule = 3
    DISPID_SGRSTWeight = 4
    DISPID_SGRSTPropertyName = 5
    DISPID_SGRSTPropertyId = 6
    DISPID_SGRSTPropertyValue = 7
    DISPID_SGRSTNextState = 8


class DISPIDSPTSI(IntFlag):
    DISPIDSPTSI_ActiveOffset = 1
    DISPIDSPTSI_ActiveLength = 2
    DISPIDSPTSI_SelectionOffset = 3
    DISPIDSPTSI_SelectionLength = 4


class SpeechRecognizerState(IntFlag):
    SRSInactive = 0
    SRSActive = 1
    SRSActiveAlways = 2
    SRSInactiveWithPurge = 3


class DISPID_SpeechRecoResult(IntFlag):
    DISPID_SRRRecoContext = 1
    DISPID_SRRTimes = 2
    DISPID_SRRAudioFormat = 3
    DISPID_SRRPhraseInfo = 4
    DISPID_SRRAlternates = 5
    DISPID_SRRAudio = 6
    DISPID_SRRSpeakAudio = 7
    DISPID_SRRSaveToMemory = 8
    DISPID_SRRDiscardResultInfo = 9


class DISPID_SpeechXMLRecoResult(IntFlag):
    DISPID_SRRGetXMLResult = 10
    DISPID_SRRGetXMLErrorInfo = 11


class SPXMLRESULTOPTIONS(IntFlag):
    SPXRO_SML = 0
    SPXRO_Alternates_SML = 1


class DISPID_SpeechRecoResult2(IntFlag):
    DISPID_SRRSetTextFeedback = 12


class DISPID_SpeechPhraseBuilder(IntFlag):
    DISPID_SPPBRestorePhraseFromMemory = 1


class DISPID_SpeechRecoResultTimes(IntFlag):
    DISPID_SRRTStreamTime = 1
    DISPID_SRRTLength = 2
    DISPID_SRRTTickCount = 3
    DISPID_SRRTOffsetFromStart = 4


class SpeechGrammarState(IntFlag):
    SGSEnabled = 1
    SGSDisabled = 0
    SGSExclusive = 3


class SpeechRuleState(IntFlag):
    SGDSInactive = 0
    SGDSActive = 1
    SGDSActiveWithAutoPause = 3
    SGDSActiveUserDelimited = 4


class SpeechWordPronounceable(IntFlag):
    SWPUnknownWordUnpronounceable = 0
    SWPUnknownWordPronounceable = 1
    SWPKnownWordPronounceable = 2


class DISPID_SpeechPhraseAlternate(IntFlag):
    DISPID_SPARecoResult = 1
    DISPID_SPAStartElementInResult = 2
    DISPID_SPANumberOfElementsInResult = 3
    DISPID_SPAPhraseInfo = 4
    DISPID_SPACommit = 5


class SPSEMANTICFORMAT(IntFlag):
    SPSMF_SAPI_PROPERTIES = 0
    SPSMF_SRGS_SEMANTICINTERPRETATION_MS = 1
    SPSMF_SRGS_SAPIPROPERTIES = 2
    SPSMF_UPS = 4
    SPSMF_SRGS_SEMANTICINTERPRETATION_W3C = 8


class DISPID_SpeechPhraseAlternates(IntEnum):
    DISPID_SPAsCount = 1
    DISPID_SPAsItem = 0
    DISPID_SPAs_NewEnum = -4


class DISPID_SpeechPhraseInfo(IntFlag):
    DISPID_SPILanguageId = 1
    DISPID_SPIGrammarId = 2
    DISPID_SPIStartTime = 3
    DISPID_SPIAudioStreamPosition = 4
    DISPID_SPIAudioSizeBytes = 5
    DISPID_SPIRetainedSizeBytes = 6
    DISPID_SPIAudioSizeTime = 7
    DISPID_SPIRule = 8
    DISPID_SPIProperties = 9
    DISPID_SPIElements = 10
    DISPID_SPIReplacements = 11
    DISPID_SPIEngineId = 12
    DISPID_SPIEnginePrivateData = 13
    DISPID_SPISaveToMemory = 14
    DISPID_SPIGetText = 15
    DISPID_SPIGetDisplayAttributes = 16


class DISPID_SpeechPhraseElement(IntFlag):
    DISPID_SPEAudioTimeOffset = 1
    DISPID_SPEAudioSizeTime = 2
    DISPID_SPEAudioStreamOffset = 3
    DISPID_SPEAudioSizeBytes = 4
    DISPID_SPERetainedStreamOffset = 5
    DISPID_SPERetainedSizeBytes = 6
    DISPID_SPEDisplayText = 7
    DISPID_SPELexicalForm = 8
    DISPID_SPEPronunciation = 9
    DISPID_SPEDisplayAttributes = 10
    DISPID_SPERequiredConfidence = 11
    DISPID_SPEActualConfidence = 12
    DISPID_SPEEngineConfidence = 13


class SpeechRuleAttributes(IntFlag):
    SRATopLevel = 1
    SRADefaultToActive = 2
    SRAExport = 4
    SRAImport = 8
    SRAInterpreter = 16
    SRADynamic = 32
    SRARoot = 64


class DISPID_SpeechPhraseElements(IntEnum):
    DISPID_SPEsCount = 1
    DISPID_SPEsItem = 0
    DISPID_SPEs_NewEnum = -4


class DISPID_SpeechPhraseReplacement(IntFlag):
    DISPID_SPRDisplayAttributes = 1
    DISPID_SPRText = 2
    DISPID_SPRFirstElement = 3
    DISPID_SPRNumberOfElements = 4


class SpeechGrammarWordType(IntFlag):
    SGDisplay = 0
    SGLexical = 1
    SGPronounciation = 2
    SGLexicalNoSpecialChars = 3


class SpeechSpecialTransitionType(IntFlag):
    SSTTWildcard = 1
    SSTTDictation = 2
    SSTTTextBuffer = 3


class DISPID_SpeechPhraseReplacements(IntEnum):
    DISPID_SPRsCount = 1
    DISPID_SPRsItem = 0
    DISPID_SPRs_NewEnum = -4


class DISPID_SpeechPhraseProperty(IntFlag):
    DISPID_SPPName = 1
    DISPID_SPPId = 2
    DISPID_SPPValue = 3
    DISPID_SPPFirstElement = 4
    DISPID_SPPNumberOfElements = 5
    DISPID_SPPEngineConfidence = 6
    DISPID_SPPConfidence = 7
    DISPID_SPPParent = 8
    DISPID_SPPChildren = 9


class SPLEXICONTYPE(IntEnum):
    eLEXTYPE_USER = 1
    eLEXTYPE_APP = 2
    eLEXTYPE_VENDORLEXICON = 4
    eLEXTYPE_LETTERTOSOUND = 8
    eLEXTYPE_MORPHOLOGY = 16
    eLEXTYPE_RESERVED4 = 32
    eLEXTYPE_USER_SHORTCUT = 64
    eLEXTYPE_RESERVED6 = 128
    eLEXTYPE_RESERVED7 = 256
    eLEXTYPE_RESERVED8 = 512
    eLEXTYPE_RESERVED9 = 1024
    eLEXTYPE_RESERVED10 = 2048
    eLEXTYPE_PRIVATE1 = 4096
    eLEXTYPE_PRIVATE2 = 8192
    eLEXTYPE_PRIVATE3 = 16384
    eLEXTYPE_PRIVATE4 = 32768
    eLEXTYPE_PRIVATE5 = 65536
    eLEXTYPE_PRIVATE6 = 131072
    eLEXTYPE_PRIVATE7 = 262144
    eLEXTYPE_PRIVATE8 = 524288
    eLEXTYPE_PRIVATE9 = 1048576
    eLEXTYPE_PRIVATE10 = 2097152
    eLEXTYPE_PRIVATE11 = 4194304
    eLEXTYPE_PRIVATE12 = 8388608
    eLEXTYPE_PRIVATE13 = 16777216
    eLEXTYPE_PRIVATE14 = 33554432
    eLEXTYPE_PRIVATE15 = 67108864
    eLEXTYPE_PRIVATE16 = 134217728
    eLEXTYPE_PRIVATE17 = 268435456
    eLEXTYPE_PRIVATE18 = 536870912
    eLEXTYPE_PRIVATE19 = 1073741824
    eLEXTYPE_PRIVATE20 = -2147483648


class SPPARTOFSPEECH(IntEnum):
    SPPS_NotOverriden = -1
    SPPS_Unknown = 0
    SPPS_Noun = 4096
    SPPS_Verb = 8192
    SPPS_Modifier = 12288
    SPPS_Function = 16384
    SPPS_Interjection = 20480
    SPPS_Noncontent = 24576
    SPPS_LMA = 28672
    SPPS_SuppressWord = 61440


class DISPID_SpeechPhraseProperties(IntEnum):
    DISPID_SPPsCount = 1
    DISPID_SPPsItem = 0
    DISPID_SPPs_NewEnum = -4


class SpeechGrammarRuleStateTransitionType(IntFlag):
    SGRSTTEpsilon = 0
    SGRSTTWord = 1
    SGRSTTRule = 2
    SGRSTTDictation = 3
    SGRSTTWildcard = 4
    SGRSTTTextBuffer = 5


class DISPID_SpeechPhraseRule(IntFlag):
    DISPID_SPRuleName = 1
    DISPID_SPRuleId = 2
    DISPID_SPRuleFirstElement = 3
    DISPID_SPRuleNumberOfElements = 4
    DISPID_SPRuleParent = 5
    DISPID_SPRuleChildren = 6
    DISPID_SPRuleConfidence = 7
    DISPID_SPRuleEngineConfidence = 8


class DISPID_SpeechPhraseRules(IntEnum):
    DISPID_SPRulesCount = 1
    DISPID_SPRulesItem = 0
    DISPID_SPRules_NewEnum = -4


class DISPID_SpeechLexicon(IntFlag):
    DISPID_SLGenerationId = 1
    DISPID_SLGetWords = 2
    DISPID_SLAddPronunciation = 3
    DISPID_SLAddPronunciationByPhoneIds = 4
    DISPID_SLRemovePronunciation = 5
    DISPID_SLRemovePronunciationByPhoneIds = 6
    DISPID_SLGetPronunciations = 7
    DISPID_SLGetGenerationChange = 8


class SPVISEMES(IntFlag):
    SP_VISEME_0 = 0
    SP_VISEME_1 = 1
    SP_VISEME_2 = 2
    SP_VISEME_3 = 3
    SP_VISEME_4 = 4
    SP_VISEME_5 = 5
    SP_VISEME_6 = 6
    SP_VISEME_7 = 7
    SP_VISEME_8 = 8
    SP_VISEME_9 = 9
    SP_VISEME_10 = 10
    SP_VISEME_11 = 11
    SP_VISEME_12 = 12
    SP_VISEME_13 = 13
    SP_VISEME_14 = 14
    SP_VISEME_15 = 15
    SP_VISEME_16 = 16
    SP_VISEME_17 = 17
    SP_VISEME_18 = 18
    SP_VISEME_19 = 19
    SP_VISEME_20 = 20
    SP_VISEME_21 = 21


class DISPID_SpeechLexiconWords(IntEnum):
    DISPID_SLWsCount = 1
    DISPID_SLWsItem = 0
    DISPID_SLWs_NewEnum = -4


class DISPID_SpeechLexiconWord(IntFlag):
    DISPID_SLWLangId = 1
    DISPID_SLWType = 2
    DISPID_SLWWord = 3
    DISPID_SLWPronunciations = 4


class DISPID_SpeechLexiconProns(IntEnum):
    DISPID_SLPsCount = 1
    DISPID_SLPsItem = 0
    DISPID_SLPs_NewEnum = -4


class DISPID_SpeechLexiconPronunciation(IntFlag):
    DISPID_SLPType = 1
    DISPID_SLPLangId = 2
    DISPID_SLPPartOfSpeech = 3
    DISPID_SLPPhoneIds = 4
    DISPID_SLPSymbolic = 5


class DISPID_SpeechPhoneConverter(IntFlag):
    DISPID_SPCLangId = 1
    DISPID_SPCPhoneToId = 2
    DISPID_SPCIdToPhone = 3


class SpeechDiscardType(IntFlag):
    SDTProperty = 1
    SDTReplacement = 2
    SDTRule = 4
    SDTDisplayText = 8
    SDTLexicalForm = 16
    SDTPronunciation = 32
    SDTAudio = 64
    SDTAlternates = 128
    SDTAll = 255


class SPDATAKEYLOCATION(IntFlag):
    SPDKL_DefaultLocation = 0
    SPDKL_CurrentUser = 1
    SPDKL_LocalMachine = 2
    SPDKL_CurrentConfig = 5


class SpeechDisplayAttributes(IntFlag):
    SDA_No_Trailing_Space = 0
    SDA_One_Trailing_Space = 2
    SDA_Two_Trailing_Spaces = 4
    SDA_Consume_Leading_Spaces = 8


class SpeechEngineConfidence(IntEnum):
    SECLowConfidence = -1
    SECNormalConfidence = 0
    SECHighConfidence = 1


class SPWORDTYPE(IntFlag):
    eWORDTYPE_ADDED = 1
    eWORDTYPE_DELETED = 2


class SPSHORTCUTTYPE(IntEnum):
    SPSHT_NotOverriden = -1
    SPSHT_Unknown = 0
    SPSHT_EMAIL = 4096
    SPSHT_OTHER = 8192
    SPPS_RESERVED1 = 12288
    SPPS_RESERVED2 = 16384
    SPPS_RESERVED3 = 20480
    SPPS_RESERVED4 = 61440


class SpeechLexiconType(IntFlag):
    SLTUser = 1
    SLTApp = 2


class SpeechPartOfSpeech(IntEnum):
    SPSNotOverriden = -1
    SPSUnknown = 0
    SPSNoun = 4096
    SPSVerb = 8192
    SPSModifier = 12288
    SPSFunction = 16384
    SPSInterjection = 20480
    SPSLMA = 28672
    SPSSuppressWord = 61440


class SpeechWordType(IntFlag):
    SWTAdded = 1
    SWTDeleted = 2


class SPFILEMODE(IntFlag):
    SPFM_OPEN_READONLY = 0
    SPFM_OPEN_READWRITE = 1
    SPFM_CREATE = 2
    SPFM_CREATE_ALWAYS = 3
    SPFM_NUM_MODES = 4


class SpeechBookmarkOptions(IntFlag):
    SBONone = 0
    SBOPause = 1


class SpeechFormatType(IntFlag):
    SFTInput = 0
    SFTSREngine = 1


class SpeechRecognitionType(IntFlag):
    SRTStandard = 0
    SRTAutopause = 1
    SRTEmulated = 2
    SRTSMLTimeout = 4
    SRTExtendableParse = 8
    SRTReSent = 16


class SpeechRunState(IntFlag):
    SRSEDone = 1
    SRSEIsSpeaking = 2


class SPVPRIORITY(IntFlag):
    SPVPRI_NORMAL = 0
    SPVPRI_ALERT = 1
    SPVPRI_OVER = 2


class SpeechRecoEvents(IntFlag):
    SREStreamEnd = 1
    SRESoundStart = 2
    SRESoundEnd = 4
    SREPhraseStart = 8
    SRERecognition = 16
    SREHypothesis = 32
    SREBookmark = 64
    SREPropertyNumChange = 128
    SREPropertyStringChange = 256
    SREFalseRecognition = 512
    SREInterference = 1024
    SRERequestUI = 2048
    SREStateChange = 4096
    SREAdaptation = 8192
    SREStreamStart = 16384
    SRERecoOtherContext = 32768
    SREAudioLevel = 65536
    SREPrivate = 262144
    SREAllEvents = 393215


class SpeechRecoContextState(IntFlag):
    SRCS_Disabled = 0
    SRCS_Enabled = 1


class SpeechRetainedAudioOptions(IntFlag):
    SRAONone = 0
    SRAORetainAudio = 1


class SPEVENTENUM(IntFlag):
    SPEI_UNDEFINED = 0
    SPEI_START_INPUT_STREAM = 1
    SPEI_END_INPUT_STREAM = 2
    SPEI_VOICE_CHANGE = 3
    SPEI_TTS_BOOKMARK = 4
    SPEI_WORD_BOUNDARY = 5
    SPEI_PHONEME = 6
    SPEI_SENTENCE_BOUNDARY = 7
    SPEI_VISEME = 8
    SPEI_TTS_AUDIO_LEVEL = 9
    SPEI_TTS_PRIVATE = 15
    SPEI_MIN_TTS = 1
    SPEI_MAX_TTS = 15
    SPEI_END_SR_STREAM = 34
    SPEI_SOUND_START = 35
    SPEI_SOUND_END = 36
    SPEI_PHRASE_START = 37
    SPEI_RECOGNITION = 38
    SPEI_HYPOTHESIS = 39
    SPEI_SR_BOOKMARK = 40
    SPEI_PROPERTY_NUM_CHANGE = 41
    SPEI_PROPERTY_STRING_CHANGE = 42
    SPEI_FALSE_RECOGNITION = 43
    SPEI_INTERFERENCE = 44
    SPEI_REQUEST_UI = 45
    SPEI_RECO_STATE_CHANGE = 46
    SPEI_ADAPTATION = 47
    SPEI_START_SR_STREAM = 48
    SPEI_RECO_OTHER_CONTEXT = 49
    SPEI_SR_AUDIO_LEVEL = 50
    SPEI_SR_RETAINEDAUDIO = 51
    SPEI_SR_PRIVATE = 52
    SPEI_ACTIVE_CATEGORY_CHANGED = 53
    SPEI_RESERVED5 = 54
    SPEI_RESERVED6 = 55
    SPEI_MIN_SR = 34
    SPEI_MAX_SR = 55
    SPEI_RESERVED1 = 30
    SPEI_RESERVED2 = 33
    SPEI_RESERVED3 = 63


class SPRECOSTATE(IntFlag):
    SPRST_INACTIVE = 0
    SPRST_ACTIVE = 1
    SPRST_ACTIVE_ALWAYS = 2
    SPRST_INACTIVE_WITH_PURGE = 3
    SPRST_NUM_STATES = 4


class SPWAVEFORMATTYPE(IntFlag):
    SPWF_INPUT = 0
    SPWF_SRENGINE = 1


class SPLOADOPTIONS(IntFlag):
    SPLO_STATIC = 0
    SPLO_DYNAMIC = 1


class SpeechVoiceEvents(IntFlag):
    SVEStartInputStream = 2
    SVEEndInputStream = 4
    SVEVoiceChange = 8
    SVEBookmark = 16
    SVEWordBoundary = 32
    SVEPhoneme = 64
    SVESentenceBoundary = 128
    SVEViseme = 256
    SVEAudioLevel = 512
    SVEPrivate = 32768
    SVEAllEvents = 33790


class SpeechVoicePriority(IntFlag):
    SVPNormal = 0
    SVPAlert = 1
    SVPOver = 2


class SpeechTokenContext(IntFlag):
    STCInprocServer = 1
    STCInprocHandler = 2
    STCLocalServer = 4
    STCRemoteServer = 16
    STCAll = 23


class SpeechTokenShellFolder(IntFlag):
    STSF_AppData = 26
    STSF_LocalAppData = 28
    STSF_CommonAppData = 35
    STSF_FlagCreate = 32768


class SpeechDataKeyLocation(IntFlag):
    SDKLDefaultLocation = 0
    SDKLCurrentUser = 1
    SDKLLocalMachine = 2
    SDKLCurrentConfig = 5


class SpeechAudioFormatType(IntEnum):
    SAFTDefault = -1
    SAFTNoAssignedFormat = 0
    SAFTText = 1
    SAFTNonStandardFormat = 2
    SAFTExtendedAudioFormat = 3
    SAFT8kHz8BitMono = 4
    SAFT8kHz8BitStereo = 5
    SAFT8kHz16BitMono = 6
    SAFT8kHz16BitStereo = 7
    SAFT11kHz8BitMono = 8
    SAFT11kHz8BitStereo = 9
    SAFT11kHz16BitMono = 10
    SAFT11kHz16BitStereo = 11
    SAFT12kHz8BitMono = 12
    SAFT12kHz8BitStereo = 13
    SAFT12kHz16BitMono = 14
    SAFT12kHz16BitStereo = 15
    SAFT16kHz8BitMono = 16
    SAFT16kHz8BitStereo = 17
    SAFT16kHz16BitMono = 18
    SAFT16kHz16BitStereo = 19
    SAFT22kHz8BitMono = 20
    SAFT22kHz8BitStereo = 21
    SAFT22kHz16BitMono = 22
    SAFT22kHz16BitStereo = 23
    SAFT24kHz8BitMono = 24
    SAFT24kHz8BitStereo = 25
    SAFT24kHz16BitMono = 26
    SAFT24kHz16BitStereo = 27
    SAFT32kHz8BitMono = 28
    SAFT32kHz8BitStereo = 29
    SAFT32kHz16BitMono = 30
    SAFT32kHz16BitStereo = 31
    SAFT44kHz8BitMono = 32
    SAFT44kHz8BitStereo = 33
    SAFT44kHz16BitMono = 34
    SAFT44kHz16BitStereo = 35
    SAFT48kHz8BitMono = 36
    SAFT48kHz8BitStereo = 37
    SAFT48kHz16BitMono = 38
    SAFT48kHz16BitStereo = 39
    SAFTTrueSpeech_8kHz1BitMono = 40
    SAFTCCITT_ALaw_8kHzMono = 41
    SAFTCCITT_ALaw_8kHzStereo = 42
    SAFTCCITT_ALaw_11kHzMono = 43
    SAFTCCITT_ALaw_11kHzStereo = 44
    SAFTCCITT_ALaw_22kHzMono = 45
    SAFTCCITT_ALaw_22kHzStereo = 46
    SAFTCCITT_ALaw_44kHzMono = 47
    SAFTCCITT_ALaw_44kHzStereo = 48
    SAFTCCITT_uLaw_8kHzMono = 49
    SAFTCCITT_uLaw_8kHzStereo = 50
    SAFTCCITT_uLaw_11kHzMono = 51
    SAFTCCITT_uLaw_11kHzStereo = 52
    SAFTCCITT_uLaw_22kHzMono = 53
    SAFTCCITT_uLaw_22kHzStereo = 54
    SAFTCCITT_uLaw_44kHzMono = 55
    SAFTCCITT_uLaw_44kHzStereo = 56
    SAFTADPCM_8kHzMono = 57
    SAFTADPCM_8kHzStereo = 58
    SAFTADPCM_11kHzMono = 59
    SAFTADPCM_11kHzStereo = 60
    SAFTADPCM_22kHzMono = 61
    SAFTADPCM_22kHzStereo = 62
    SAFTADPCM_44kHzMono = 63
    SAFTADPCM_44kHzStereo = 64
    SAFTGSM610_8kHzMono = 65
    SAFTGSM610_11kHzMono = 66
    SAFTGSM610_22kHzMono = 67
    SAFTGSM610_44kHzMono = 68


class SPAUDIOOPTIONS(IntFlag):
    SPAO_NONE = 0
    SPAO_RETAIN_AUDIO = 1


class SPBOOKMARKOPTIONS(IntFlag):
    SPBO_NONE = 0
    SPBO_PAUSE = 1
    SPBO_AHEAD = 2
    SPBO_TIME_UNITS = 4


class SPCONTEXTSTATE(IntFlag):
    SPCS_DISABLED = 0
    SPCS_ENABLED = 1


class SPGRAMMARWORDTYPE(IntFlag):
    SPWT_DISPLAY = 0
    SPWT_LEXICAL = 1
    SPWT_PRONUNCIATION = 2
    SPWT_LEXICAL_NO_SPECIAL_CHARS = 3


class SPRULESTATE(IntFlag):
    SPRS_INACTIVE = 0
    SPRS_ACTIVE = 1
    SPRS_ACTIVE_WITH_AUTO_PAUSE = 3
    SPRS_ACTIVE_USER_DELIMITED = 4


class SPWORDPRONOUNCEABLE(IntFlag):
    SPWP_UNKNOWN_WORD_UNPRONOUNCEABLE = 0
    SPWP_UNKNOWN_WORD_PRONOUNCEABLE = 1
    SPWP_KNOWN_WORD_PRONOUNCEABLE = 2


class SPGRAMMARSTATE(IntFlag):
    SPGS_DISABLED = 0
    SPGS_ENABLED = 1
    SPGS_EXCLUSIVE = 3


class SPINTERFERENCE(IntFlag):
    SPINTERFERENCE_NONE = 0
    SPINTERFERENCE_NOISE = 1
    SPINTERFERENCE_NOSIGNAL = 2
    SPINTERFERENCE_TOOLOUD = 3
    SPINTERFERENCE_TOOQUIET = 4
    SPINTERFERENCE_TOOFAST = 5
    SPINTERFERENCE_TOOSLOW = 6
    SPINTERFERENCE_LATENCY_WARNING = 7
    SPINTERFERENCE_LATENCY_TRUNCATE_BEGIN = 8
    SPINTERFERENCE_LATENCY_TRUNCATE_END = 9


class SPADAPTATIONRELEVANCE(IntFlag):
    SPAR_Unknown = 0
    SPAR_Low = 1
    SPAR_Medium = 2
    SPAR_High = 3


class SPCATEGORYTYPE(IntFlag):
    SPCT_COMMAND = 0
    SPCT_DICTATION = 1
    SPCT_SLEEP = 2
    SPCT_SUB_COMMAND = 3
    SPCT_SUB_DICTATION = 4


SPAUDIOSTATE = _SPAUDIOSTATE
SPSTREAMFORMATTYPE = SPWAVEFORMATTYPE


__all__ = [
    'DISPID_SPRsItem', 'SpeechRecoContextState', 'SSFMOpenForRead',
    'DISPID_SRGSetWordSequenceData', 'DISPID_SPRs_NewEnum',
    'DISPID_SPIAudioSizeTime', 'SPSModifier', 'SPEI_SOUND_START',
    'ISpeechDataKey', 'SVEViseme', 'SPRECORESULTTIMES',
    'SpeechLexiconType', 'STCInprocHandler', 'ISpeechRecoResultTimes',
    'DISPID_SOTCGetDataKey', 'DISPID_SGRsDynamic',
    'SREPropertyNumChange', 'DISPID_SDKEnumValues',
    'DISPIDSPTSI_ActiveLength', 'DISPID_SPPConfidence',
    'SPSEMANTICERRORINFO', 'DISPID_SAFGuid', 'SAFT8kHz16BitStereo',
    'DISPID_SOTGetAttribute', 'DISPID_SRCEPropertyStringChange',
    'DISPID_SVEAudioLevel', 'DISPID_SRGRecoContext', 'SPSFunction',
    'SpeechCategoryRecognizers', 'SVSFVoiceMask', 'SRSActive',
    'DISPID_SRCRetainedAudio', 'ISpPhoneticAlphabetConverter',
    'DISPID_SPEAudioTimeOffset', 'SGLexical', 'SP_VISEME_18',
    'DISPID_SRGId', 'DISPID_SRCVoicePurgeEvent',
    'DISPID_SpeechGrammarRuleStateTransitions', 'SPDKL_CurrentConfig',
    'DISPID_SpeechObjectTokens', 'DISPID_SRAudioInput',
    'SpeechVisemeType', 'SPXMLRESULTOPTIONS', 'DISPID_SPELexicalForm',
    'DISPID_SABIBufferSize', 'SECLowConfidence',
    'DISPID_SVEStreamEnd', 'DISPID_SGRSTs_NewEnum',
    'DISPID_SGRSTWeight', 'ISpeechAudioBufferInfo',
    'DISPID_SRSNumberOfActiveRules', 'DISPID_SVSInputSentenceLength',
    'DISPID_SPIAudioStreamPosition', 'DISPID_SVResume', 'SRAImport',
    'DISPID_SASFreeBufferSpace', 'DISPID_SLWType', 'DISPID_SPPValue',
    'DISPID_SMSGetData', 'DISPID_SASetState', 'SFTInput',
    'ISpRecoResult', 'SAFT8kHz16BitMono', 'SAFTGSM610_8kHzMono',
    'DISPID_SCSBaseStream', 'SVSFParseSapi', 'SPPHRASEREPLACEMENT',
    'SGRSTTWord', 'SPWF_SRENGINE', 'DISPID_SpeechVoice',
    'SpeechBookmarkOptions', 'DISPID_SGRName',
    'DISPID_SLRemovePronunciationByPhoneIds', 'SDKLCurrentUser',
    'SPCONTEXTSTATE', 'Speech_StreamPos_RealTime',
    'DISPID_SRCCreateResultFromMemory', 'SpeechTokenKeyUI',
    'DISPID_SRGCmdLoadFromProprietaryGrammar',
    'ISpeechPhraseProperty', 'DISPID_SpeechGrammarRules',
    'SpeechWordType', 'SPEI_REQUEST_UI', 'SPRST_INACTIVE_WITH_PURGE',
    'SPEI_RESERVED2', 'DISPID_SLWWord', 'DISPID_SGRsCommitAndSave',
    'SLODynamic', 'SBONone', 'SP_VISEME_17',
    'DISPID_SVAllowAudioOuputFormatChangesOnNextSet',
    'SDTDisplayText', 'SPEI_VOICE_CHANGE', 'SGDSActiveUserDelimited',
    'SpeechTokenKeyFiles', 'DISPID_SGRsCount', 'DISPID_SPIRule',
    'ISpeechAudioStatus', 'SpeechGrammarTagDictation',
    'DISPID_SRIsShared', 'DISPID_SpeechVoiceEvent',
    'ISpeechLexiconWord', 'DISPID_SRSCurrentStreamNumber',
    'SP_VISEME_8', 'DISPID_SVPause', 'SPFILEMODE',
    'SPEI_END_SR_STREAM', 'SPEI_RESERVED3', 'DISPID_SLWs_NewEnum',
    'SRADefaultToActive', 'DISPID_SAFType', 'SP_VISEME_10',
    'eLEXTYPE_PRIVATE13', 'DISPID_SMSSetData', 'SVF_Emphasis',
    'ISpeechAudio', 'ISpeechGrammarRules', 'DISPID_SPPParent',
    'SpPhraseInfoBuilder', 'DISPID_SVSpeak', 'eLEXTYPE_PRIVATE7',
    'DISPID_SPPFirstElement', 'ISpAudio',
    'SpeechPropertyHighConfidenceThreshold', 'SPAR_Medium',
    'SREPropertyStringChange', 'SP_VISEME_11', 'SPEI_RESERVED1',
    'DISPID_SpeechObjectToken', 'SVP_3', 'eLEXTYPE_USER_SHORTCUT',
    'DISPID_SRRRecoContext', 'DISPID_SPPsCount', 'SREBookmark',
    'SAFTCCITT_uLaw_8kHzStereo', 'DISPID_SRSetPropertyNumber',
    'SAFTCCITT_uLaw_22kHzStereo', 'SpNotifyTranslator',
    'DISPID_SRRAlternates', 'SPLO_DYNAMIC', 'DISPID_SGRSTransitions',
    'SVSFParseAutodetect', 'SPLOADOPTIONS', 'SAFT11kHz16BitMono',
    'SAFT22kHz16BitMono', 'SAFTCCITT_uLaw_22kHzMono',
    'DISPID_SpeechAudioFormat', 'tagSPTEXTSELECTIONINFO',
    'SVEVoiceChange', 'SAFT32kHz8BitMono', 'DISPID_SADefaultFormat',
    'DISPID_SVGetVoices', 'DISPID_SGRSAddRuleTransition',
    'DISPID_SPRDisplayAttributes', 'SpeechVoicePriority',
    'SPXRO_Alternates_SML', 'DISPID_SRCEAdaptation',
    'DISPID_SOTsItem', 'DISPID_SGRInitialState', 'DISPID_SPPChildren',
    'eLEXTYPE_RESERVED7', 'SPRS_ACTIVE', 'SAFT44kHz16BitMono',
    'ISpObjectWithToken', 'SRARoot', 'SDTProperty', 'SP_VISEME_16',
    'SAFTCCITT_uLaw_8kHzMono', 'SpSharedRecoContext',
    'SAFTCCITT_ALaw_8kHzStereo', 'DISPID_SGRsItem',
    'SpeechPropertyLowConfidenceThreshold', 'SP_VISEME_7',
    'DISPID_SLPPhoneIds', 'DISPID_SRCCreateGrammar',
    'SAFT22kHz8BitMono', 'SAFTADPCM_8kHzMono', 'SGDisplay',
    'SVSFIsNotXML', 'SSFMCreate', 'DISPID_SRGCmdSetRuleState',
    'typelib_path', 'SPSInterjection', 'ISpeechVoice',
    'STCInprocServer', 'ISpNotifyTranslator', 'SITooFast',
    'SpCustomStream', 'SAFT24kHz8BitMono',
    'DISPID_SPPBRestorePhraseFromMemory', 'DISPID_SLPSymbolic',
    'ISpeechGrammarRuleStateTransition', 'SPCS_DISABLED',
    'DISPID_SRState', 'DISPID_SVGetAudioInputs',
    'ISpeechGrammarRuleStateTransitions', 'DISPID_SRGCommit',
    'DISPID_SVSyncronousSpeakTimeout', 'ISpRecoCategory',
    'SPEI_SOUND_END', 'SpeechRecoEvents', 'SPEI_HYPOTHESIS',
    'ISpRecoGrammar2', 'SECNormalConfidence', 'IEnumString', 'SVP_11',
    'DISPID_SVEBookmark', 'DISPID_SpeechFileStream',
    'DISPID_SPEActualConfidence', 'DISPID_SPRsCount',
    'ISpeechLexiconPronunciation', 'DISPID_SVSInputSentencePosition',
    'SREStateChange', 'DISPID_SOTDisplayUI',
    'SAFTCCITT_uLaw_11kHzStereo', 'SAFTADPCM_11kHzStereo',
    'DISPID_SPANumberOfElementsInResult',
    'DISPID_SOTGetStorageFileName', 'DISPID_SRCRetainedAudioFormat',
    'DISPID_SABIMinNotification', 'SPDKL_CurrentUser',
    'DISPID_SRGState', 'SAFT11kHz8BitStereo', '__MIDL_IWinTypes_0009',
    'STCAll', 'SpeechCategoryVoices', 'SSTTDictation', 'SGRSTTRule',
    'DISPID_SOTCreateInstance', 'DISPID_SASNonBlockingIO',
    'SpeechGrammarTagWildcard', 'SpeechCategoryRecoProfiles',
    'SPWORDPRONUNCIATION', 'SPPS_SuppressWord', 'SAFT24kHz8BitStereo',
    'SRTExtendableParse', 'SAFTCCITT_ALaw_44kHzMono', 'SVP_14',
    'SPEI_WORD_BOUNDARY', 'tagSPPROPERTYINFO', 'SPEVENT',
    'SPCATEGORYTYPE', 'SDA_One_Trailing_Space', 'SpCompressedLexicon',
    'SPAS_CLOSED', 'DISPID_SPEAudioSizeBytes',
    'DISPID_SRCRequestedUIType', 'SVP_17', 'SVP_16',
    'SpSharedRecognizer', 'SGRSTTTextBuffer',
    'DISPID_SRGetRecognizers', 'DISPID_SpeechRecoResult2',
    'DISPID_SPRuleId', 'SAFT12kHz8BitMono', 'SAFT44kHz8BitMono',
    'DISPID_SOTCategory', 'SPEI_PHRASE_START', 'STCLocalServer',
    'DISPID_SVEStreamStart', 'DISPID_SPIGetDisplayAttributes',
    'SPVPRIORITY', 'SVP_20', 'DISPID_SOTIsUISupported',
    'SPDATAKEYLOCATION', 'SPBO_NONE', 'SpeechAudioFormatGUIDWave',
    'SpeechLoadOption', 'DISPID_SPIElements', 'DISPID_SRRTTickCount',
    'DISPID_SpeechLexiconWord', 'SVP_4', 'SpeechVisemeFeature',
    'DISPID_SPEPronunciation', 'SpeechRunState',
    'SPEI_END_INPUT_STREAM', 'SDTPronunciation', 'DISPIDSPRG',
    'ISpeechPhraseRules', 'SVP_19', 'SGDSActive', 'SECFDefault',
    'SRTStandard', 'SAFT11kHz16BitStereo', 'Speech_StreamPos_Asap',
    'SPADAPTATIONRELEVANCE', 'SPSHT_EMAIL', 'DISPID_SWFEChannels',
    'SGRSTTDictation', 'DISPID_SpeechVoiceStatus', 'SPAS_STOP',
    'SVSFParseMask', 'DISPID_SOTId', 'SWPUnknownWordPronounceable',
    'SFTSREngine', 'ISpeechMMSysAudio', 'eLEXTYPE_RESERVED10',
    'DISPID_SLPLangId', 'SPSLMA', 'DISPID_SPRText',
    'SVEEndInputStream', 'SpVoice', 'DISPID_SASCurrentSeekPosition',
    'SpeechAudioVolume', 'DISPID_SpeechRecoContextEvents',
    'DISPID_SLPsItem', 'SPRST_ACTIVE_ALWAYS', 'SVEBookmark',
    'DISPID_SOTs_NewEnum', 'DISPID_SABufferInfo', 'SGPronounciation',
    'SPPS_Function', 'ISpeechVoiceStatus', 'SPCT_DICTATION',
    'SDTAudio', 'ISpProperties', 'DISPID_SVEEnginePrivate', 'Library',
    'SP_VISEME_2', 'IEnumSpObjectTokens', 'SpeechTokenContext',
    'SpeechRecoProfileProperties', 'DISPID_SRCERecognition',
    'LONG_PTR', 'DISPID_SRCEStartStream', 'ISpPhraseAlt', 'SPXRO_SML',
    'SPSHORTCUTTYPE', 'ISpeechPhraseAlternates', 'SBOPause',
    'STSF_LocalAppData', 'SGRSTTWildcard', 'SDKLCurrentConfig',
    'DISPID_SVEWord', 'DISPID_SGRSTsItem',
    'DISPID_SpeechLexiconWords', 'SPPS_Unknown', 'SDTLexicalForm',
    'SGDSActiveWithAutoPause', 'SpeechPropertyAdaptationOn',
    'SRTSMLTimeout', 'SPRECOSTATE', 'ISpPhrase',
    'ISpeechXMLRecoResult', 'SWTAdded', 'SAFT48kHz8BitStereo',
    'SPWF_INPUT', 'SDTRule', 'DISPID_SWFEFormatTag', 'SREAllEvents',
    'eLEXTYPE_RESERVED4', 'SPGRAMMARWORDTYPE', 'SPINTERFERENCE_NONE',
    'SPCT_SUB_DICTATION', 'eLEXTYPE_USER', 'DISPID_SPARecoResult',
    'DISPID_SRCEPhraseStart', 'SLOStatic', 'SPPS_LMA',
    'DISPID_SAStatus', 'DISPID_SLAddPronunciationByPhoneIds',
    'DISPID_SpeechPhoneConverter', 'SECFIgnoreWidth', 'SVP_2',
    'DISPID_SVAudioOutput', 'SPPS_RESERVED2', 'SPEI_SR_PRIVATE',
    'SpMMAudioEnum', '_ISpeechVoiceEvents', 'SPWT_LEXICAL',
    'DISPID_SGRSTPropertyId', 'ISpeechGrammarRuleState',
    'ISpeechGrammarRule', 'DISPID_SpeechCustomStream',
    'DISPID_SPCPhoneToId', 'DISPID_SOTMatchesAttributes',
    'SAFT32kHz16BitMono', 'DISPID_SVSpeakCompleteEvent',
    'ISpeechPhraseReplacements', 'SREPrivate', 'SINoise',
    'SPEI_START_INPUT_STREAM', 'eLEXTYPE_PRIVATE18', 'SpStream',
    'DISPID_SVAlertBoundary', 'SpeechGrammarRuleStateTransitionType',
    'DISPID_SRCEFalseRecognition', 'eLEXTYPE_PRIVATE19',
    'SPRST_NUM_STATES', 'SAFTNoAssignedFormat', 'SRSActiveAlways',
    'SAFT24kHz16BitStereo', 'SPPS_Verb', 'Speech_Max_Pron_Length',
    'DISPID_SRRTLength', 'DISPID_SVDisplayUI',
    'SPSMF_SRGS_SEMANTICINTERPRETATION_W3C', 'DISPIDSPTSI',
    'SPAUDIOBUFFERINFO', 'SVF_None', 'SRTAutopause',
    'DISPID_SDKGetBinaryValue', 'SECFNoSpecialChars', 'SPLO_STATIC',
    'SPEVENTSOURCEINFO', 'SAFTExtendedAudioFormat',
    'DISPID_SRSetPropertyString', 'DISPID_SLPPartOfSpeech', 'SVP_21',
    'SpeechRetainedAudioOptions', 'SP_VISEME_19', 'SDKLLocalMachine',
    '_SPAUDIOSTATE', 'DISPID_SRAudioInputStream', 'DISPID_SPAsCount',
    'DISPID_SPRuleNumberOfElements', 'SPINTERFERENCE_LATENCY_WARNING',
    'SPSVerb', 'SPWP_KNOWN_WORD_PRONOUNCEABLE',
    'SpeechVoiceSpeakFlags', 'SPEI_RECO_STATE_CHANGE',
    'SAFT8kHz8BitStereo', 'DISPID_SPPs_NewEnum', 'ISpNotifySource',
    'SpeechCategoryAudioIn', 'DISPID_SRCAudioInInterferenceStatus',
    'ISpShortcut', 'DISPID_SVESentenceBoundary',
    'DISPID_SPRuleChildren', 'SPRULESTATE', 'SGSExclusive',
    'ISpeechPhoneConverter', 'DISPID_SLPsCount', 'SPRST_ACTIVE',
    'SAFTCCITT_uLaw_44kHzStereo', 'DISPID_SpeechAudio',
    'SRERecognition', 'SVSFPersistXML', 'DISPID_SMSADeviceId',
    'SPRST_INACTIVE', 'SPRECOGNIZERSTATUS',
    'DISPID_SGRSTPropertyName', 'DISPID_SOTSetId', 'DISPID_SLWsItem',
    'SPRS_INACTIVE', 'DISPID_SpeechLexiconProns',
    'DISPID_SpeechAudioStatus', 'SpPhoneticAlphabetConverter',
    'DISPID_SRCEPropertyNumberChange', 'SAFTTrueSpeech_8kHz1BitMono',
    'ISpStreamFormatConverter', 'SPINTERFERENCE_TOOFAST',
    'SPBO_TIME_UNITS', 'SPGS_DISABLED', 'SpObjectToken',
    'SP_VISEME_14', 'Speech_Max_Word_Length', 'SREFalseRecognition',
    'SPGRAMMARSTATE', 'DISPID_SOTGetDescription',
    'DISPID_SREmulateRecognition', 'SVSFUnusedFlags',
    'DISPID_SRRecognizer', 'SVP_15', 'DISPIDSPTSI_SelectionOffset',
    'SPSMF_SRGS_SEMANTICINTERPRETATION_MS', 'DISPID_SVEVoiceChange',
    'SRCS_Disabled', 'SAFTCCITT_ALaw_22kHzStereo', 'SPSEMANTICFORMAT',
    'DISPID_SGRSAddWordTransition', 'DISPID_SAFGetWaveFormatEx',
    'DISPID_SGRsFindRule', 'DISPID_SLGetWords',
    'SAFTADPCM_44kHzStereo', 'SLTUser', 'DISPID_SGRClear',
    'DISPID_SpeechRecoResultTimes', 'DISPID_SPEDisplayText',
    'SPEI_UNDEFINED', '__MIDL___MIDL_itf_sapi_0000_0020_0002',
    'DISPID_SpeechPhraseProperties', 'SPEI_PROPERTY_NUM_CHANGE',
    'DISPID_SRAllowAudioInputFormatChangesOnNextSet',
    'DISPID_SpeechPhraseElement', 'DISPID_SpeechRecoResult',
    'DISPID_SVSPhonemeId', 'DISPID_SAEventHandle',
    'SPSTREAMFORMATTYPE', 'SAFTNonStandardFormat', 'SPVPRI_NORMAL',
    'DISPID_SPRuleParent', 'SPBO_PAUSE', 'SPSHT_NotOverriden',
    'SPSHORTCUTPAIR', 'DISPID_SABufferNotifySize',
    'eLEXTYPE_PRIVATE6', 'ISpeechPhraseElement',
    'SpeechEmulationCompareFlags', 'DISPID_SPIStartTime',
    'DISPID_SpeechRecoContext', 'DISPID_SRGCmdLoadFromFile',
    'DISPIDSPTSI_ActiveOffset', 'DISPID_SPACommit', 'SPCT_SLEEP',
    'ISpRecoGrammar', 'WAVEFORMATEX', 'SpTextSelectionInformation',
    'SREAdaptation', 'ISpeechAudioFormat', 'eLEXTYPE_PRIVATE8',
    'DISPID_SpeechPhraseRule', 'SpeechRecognitionType',
    'DISPID_SPIGrammarId', 'DISPID_SOTRemove',
    'ISpeechTextSelectionInformation', 'SAFT44kHz16BitStereo',
    'SVP_18', 'SRSInactive', 'SRATopLevel', 'SAFT16kHz16BitMono',
    'SpeechRegistryLocalMachineRoot', 'ISpeechFileStream',
    'DISPID_SPRulesItem', 'DISPID_SWFEBlockAlign',
    'SAFTCCITT_ALaw_11kHzStereo', 'SPCS_ENABLED', 'SP_VISEME_1',
    'SAFTDefault', 'DISPID_SPPEngineConfidence',
    'eLEXTYPE_MORPHOLOGY', 'SVSFParseSsml', 'SpeechMicTraining',
    'SVP_13', 'eLEXTYPE_VENDORLEXICON', 'SVEAudioLevel',
    'SAFT22kHz8BitStereo', 'DISPID_SPCLangId',
    'ISpeechPhraseProperties', 'SPEI_SENTENCE_BOUNDARY',
    'DISPID_SRCEEndStream', 'SAFTADPCM_22kHzMono',
    'SpStreamFormatConverter', 'DISPID_SpeechPhraseAlternate',
    'SpeechAddRemoveWord', 'SpeechInterference', 'SP_VISEME_15',
    'DISPID_SOTCId', 'DISPID_SPAPhraseInfo',
    'SAFTCCITT_ALaw_22kHzMono', 'DISPID_SVSLastStreamNumberQueued',
    'eLEXTYPE_PRIVATE12', 'SPDKL_LocalMachine',
    'SAFTADPCM_22kHzStereo', 'ISpRecoContext2', 'DISPID_SVEViseme',
    'SPGS_ENABLED', 'DISPID_SDKCreateKey',
    'SSSPTRelativeToCurrentPosition', 'SPSNoun', 'eLEXTYPE_PRIVATE16',
    'ISpeechPhraseInfo', 'DISPID_SVIsUISupported',
    'DISPID_SRCEInterference', 'DISPID_SWFEBitsPerSample',
    'DISPID_SRProfile', 'DISPID_SBSWrite', 'SVP_7',
    'SPEI_SR_BOOKMARK', 'SpMMAudioIn', 'SVSFNLPMask',
    'SpInProcRecoContext', 'SPEI_TTS_AUDIO_LEVEL', 'STSF_AppData',
    'SpeechAudioFormatType', 'SpResourceManager',
    'SPEI_SR_AUDIO_LEVEL', 'SVSFDefault', 'DISPID_SRGIsPronounceable',
    'DISPID_SpeechPhraseAlternates', 'SRTReSent',
    'SpeechVoiceSkipTypeSentence', 'SINoSignal', 'SpInprocRecognizer',
    'DISPID_SVVolume', 'DISPID_SpeechRecognizer',
    'DISPID_SpeechPhraseBuilder', 'SPSHORTCUTPAIRLIST',
    'SPTEXTSELECTIONINFO', 'SPSMF_SAPI_PROPERTIES',
    'SpeechDisplayAttributes', 'DISPID_SRCreateRecoContext',
    'SP_VISEME_9', 'DISPID_SpeechGrammarRule',
    'DISPIDSPTSI_SelectionLength', 'eWORDTYPE_DELETED',
    'DISPID_SDKEnumKeys', 'DISPID_SPRules_NewEnum', 'DISPID_SLPType',
    'DISPID_SVGetAudioOutputs', 'SRSEDone', 'SRERequestUI',
    'SpObjectTokenCategory', 'DISPID_SpeechWaveFormatEx',
    'SpNullPhoneConverter', 'DISPID_SFSOpen', 'DISPID_SVPriority',
    'DISPID_SVGetProfiles', 'DISPID_SpeechPhraseReplacement',
    'SPWP_UNKNOWN_WORD_UNPRONOUNCEABLE', 'DISPID_SpeechDataKey',
    'DISPID_SPRFirstElement', 'DISPID_SRCCmdMaxAlternates',
    'SPVPRI_ALERT', 'SPEI_ADAPTATION', 'SVP_5', 'SRESoundEnd',
    'SPPS_RESERVED4', 'SPCT_SUB_COMMAND', 'SPWORD',
    '_ISpeechRecoContextEvents', 'DISPID_SpeechGrammarRuleState',
    'DISPID_SGRs_NewEnum', 'ISpGrammarBuilder',
    'DISPID_SLGenerationId', 'SAFT48kHz16BitMono', 'SRTEmulated',
    'DISPID_SVSLastBookmarkId', 'SpeechStreamFileMode', 'SVP_0',
    'DISPID_SWFEAvgBytesPerSec', 'SpeechCategoryAudioOut',
    'ISpRecoContext', 'DISPID_SRGetFormat', 'SPINTERFERENCE',
    'DISPID_SVEventInterests', 'SPWORDLIST', 'DISPID_SPIEngineId',
    'SVSFlagsAsync', 'SSSPTRelativeToStart', 'DISPID_SDKDeleteKey',
    'DISPID_SpeechAudioBufferInfo', 'SP_VISEME_20', 'SPBINARYGRAMMAR',
    'SVPOver', 'SPWORDPRONOUNCEABLE',
    'DISPID_SRAllowVoiceFormatMatchingOnNextSet', 'eLEXTYPE_PRIVATE3',
    'DISPID_SLGetGenerationChange', 'SASPause',
    'DISPID_SRRGetXMLResult', 'SREInterference', 'SECFIgnoreKanaType',
    'SDTAlternates', 'ISpLexicon', 'DISPID_SPAsItem',
    'ISpeechRecoResult2', 'DISPID_SGRsCommit',
    'SPINTERFERENCE_TOOLOUD', 'DISPID_SPPNumberOfElements',
    'SAFTCCITT_uLaw_11kHzMono', 'DISPID_SDKGetStringValue',
    'SPPS_RESERVED3', 'SVEPhoneme', 'DISPID_SVRate', 'SVP_12',
    'SPSHT_Unknown', 'SpeechGrammarWordType', 'SPWT_DISPLAY',
    'SVEStartInputStream', 'eLEXTYPE_PRIVATE10', 'SP_VISEME_21',
    'DISPID_SOTsCount', 'DISPID_SPRuleEngineConfidence',
    'DISPID_SRGetPropertyString', 'DISPID_SPIProperties',
    'SpPhoneConverter', 'DISPID_SPERetainedSizeBytes',
    'DISPID_SGRsAdd', 'ISpeechPhraseRule', 'SECHighConfidence',
    'DISPID_SRGDictationSetState', 'ISpEventSource',
    'SpeechTokenShellFolder', 'SPCT_COMMAND', 'SP_VISEME_4',
    'DISPID_SpeechPhraseReplacements', 'DISPID_SPEsItem',
    'DISPID_SPEsCount', 'SPGS_EXCLUSIVE', 'DISPID_SVSVisemeId',
    'DISPID_SVSLastResult', 'SAFTCCITT_ALaw_11kHzMono',
    'DISPID_SRRPhraseInfo', 'DISPID_SPIEnginePrivateData',
    'DISPID_SLWsCount', 'DISPID_SDKDeleteValue', 'SSTTWildcard',
    'SpeechDictationTopicSpelling', 'ISpeechRecognizerStatus',
    'SPEI_TTS_PRIVATE', 'SPAR_Unknown', 'DISPID_SPIAudioSizeBytes',
    'SPPHRASEPROPERTY', 'SPEVENTENUM', 'SRCS_Enabled',
    'SAFTCCITT_ALaw_8kHzMono', 'SPEI_RECOGNITION',
    'SAFTADPCM_8kHzStereo', 'DISPID_SRRDiscardResultInfo',
    'SPFM_CREATE_ALWAYS', 'SAFTGSM610_22kHzMono', 'DISPID_SOTDataKey',
    'DISPID_SpeechMemoryStream', 'SVEAllEvents', 'DISPID_SVStatus',
    'DISPID_SRRTStreamTime', 'DISPID_SRSAudioStatus',
    'DISPID_SGRSTType', 'SAFT16kHz16BitStereo',
    'DISPID_SVSInputWordPosition', 'SpLexicon', 'ISpeechCustomStream',
    'DISPID_SRRSaveToMemory', '_RemotableHandle', 'SPSHT_OTHER',
    'SVPAlert', 'ISpeechResourceLoader', 'ISpRecognizer3',
    'DISPID_SLGetPronunciations', 'DISPID_SRCEHypothesis',
    'SAFT48kHz8BitMono', 'SPRS_ACTIVE_USER_DELIMITED',
    'DISPID_SRCResume', 'DISPID_SRCState',
    'SDA_Consume_Leading_Spaces', 'DISPID_SWFESamplesPerSec',
    'SVSFNLPSpeakPunc', 'DISPID_SFSClose',
    'DISPID_SRSSupportedLanguages', 'DISPID_SRGCmdSetRuleIdState',
    'DISPID_SGRSAddSpecialTransition', 'DISPID_SPEAudioSizeTime',
    'eLEXTYPE_PRIVATE4', 'SREAudioLevel', 'SPEI_MIN_TTS',
    'SPFM_CREATE', 'ISpeechRecoContext', 'SAFT32kHz8BitStereo',
    'SPAR_High', 'DISPID_SRStatus', 'ISpDataKey', 'SpShortcut',
    'SAFTText', 'DISPID_SRRTOffsetFromStart', 'SPEI_SR_RETAINEDAUDIO',
    'DISPID_SRCBookmark', 'SPDKL_DefaultLocation',
    'DISPID_SPILanguageId', 'SREStreamEnd', 'DISPID_SPPsItem',
    'SRAORetainAudio', 'DISPID_SGRSTRule', 'SpeechEngineProperties',
    'eLEXTYPE_PRIVATE2', 'SVPNormal', 'DISPID_SRCVoice',
    'ISpResourceManager', 'SAFT11kHz8BitMono',
    'SPRS_ACTIVE_WITH_AUTO_PAUSE', 'ISpeechLexiconPronunciations',
    'SPPARTOFSPEECH', 'SVSFPurgeBeforeSpeak', 'SAFT8kHz8BitMono',
    'DISPID_SBSRead', 'DISPID_SVWaitUntilDone', 'SPPS_Noun',
    'ISpeechRecognizer', 'SPEI_TTS_BOOKMARK', 'DISPID_SGRSRule',
    'DISPID_SGRSTNextState', 'DISPID_SPRNumberOfElements',
    'eLEXTYPE_PRIVATE14', 'ISpObjectTokenCategory', 'IStream',
    'DISPID_SpeechObjectTokenCategory', 'SpeechDataKeyLocation',
    'DISPID_SRRGetXMLErrorInfo', 'SAFT44kHz8BitStereo',
    'SPINTERFERENCE_LATENCY_TRUNCATE_END', 'ISpeechObjectTokens',
    'SPEI_PROPERTY_STRING_CHANGE', 'SAFT16kHz8BitMono',
    'SPEI_RESERVED5', 'SpeechEngineConfidence',
    'SAFT48kHz16BitStereo', 'ISpPhoneticAlphabetSelection',
    'eLEXTYPE_PRIVATE11', 'SPEI_RECO_OTHER_CONTEXT',
    'SpeechCategoryAppLexicons', 'SWTDeleted', 'STCRemoteServer',
    'SAFT32kHz16BitStereo', 'DISPID_SGRAddState',
    'DISPID_SOTCDefault', 'DISPID_SRGDictationLoad',
    'DISPID_SRGetPropertyNumber', 'DISPID_SPPId', 'SGRSTTEpsilon',
    'SP_VISEME_0', 'DISPID_SLWLangId', 'DISPID_SLPs_NewEnum',
    'SSFMOpenReadWrite', 'SpeechPropertyComplexResponseSpeed',
    'DISPID_SRCEAudioLevel', 'SPVPRI_OVER',
    'SpeechTokenIdUserLexicon', 'DISPID_SASState', 'SpFileStream',
    'SpeechVoiceEvents', 'eLEXTYPE_RESERVED9', 'eLEXTYPE_PRIVATE9',
    'DISPID_SOTCEnumerateTokens', 'SPEI_START_SR_STREAM',
    'SAFT12kHz8BitStereo', 'SVP_8', 'DISPID_SRCPause',
    'DISPID_SRGCmdLoadFromObject', 'SPSERIALIZEDRESULT',
    'DISPID_SVSRunningState', 'SPPS_Modifier', 'DISPID_SPRulesCount',
    'ISpRecognizer2', 'DISPID_SDKOpenKey', 'SVEWordBoundary',
    'SPSSuppressWord', 'DISPID_SPEs_NewEnum', 'DISPID_SVEPhoneme',
    'SPFM_NUM_MODES', 'DISPID_SRGSetTextSelection',
    'ISpeechPhraseInfoBuilder', 'SAFT22kHz16BitStereo',
    'SWPUnknownWordUnpronounceable', 'eLEXTYPE_PRIVATE5',
    'eLEXTYPE_PRIVATE1', 'SVP_1', 'DISPID_SRSClsidEngine',
    'SGLexicalNoSpecialChars', 'SPAUDIOSTATE', 'STSF_CommonAppData',
    'SAFTGSM610_11kHzMono', 'SAFTCCITT_ALaw_44kHzStereo',
    'DISPID_SVAudioOutputStream', 'SVSFIsFilename', 'SLTApp',
    'DISPID_SRCEventInterests', 'SpeechVoiceCategoryTTSRate',
    'SAFTADPCM_11kHzMono', 'SP_VISEME_12', 'DISPID_SpeechPhraseInfo',
    'eLEXTYPE_RESERVED8', 'SPAR_Low', 'SITooLoud',
    'SpeechGrammarState', 'DISPID_SGRAddResource',
    'SAFT24kHz16BitMono', 'SPEI_VISEME', 'DISPID_SRDisplayUI',
    'DISPID_SRGCmdLoadFromResource', 'DISPID_SPAs_NewEnum',
    'ISpeechLexiconWords', 'DISPID_SRGReset', 'SITooQuiet',
    'DISPID_SRRSetTextFeedback', 'SpeechTokenKeyAttributes',
    'DISPID_SVSpeakStream', 'SPWAVEFORMATTYPE', 'ISpStream',
    'DISPID_SMSALineId', 'SPWT_LEXICAL_NO_SPECIAL_CHARS',
    'DISPID_SRRSpeakAudio', 'SPINTERFERENCE_TOOQUIET', 'SRADynamic',
    'DISPID_SpeechXMLRecoResult', 'SpAudioFormat',
    'DISPID_SRGCmdLoadFromMemory', 'DISPID_SDKGetlongValue',
    'DISPID_SPIGetText', 'DISPID_SpeechBaseStream',
    'ISpeechRecoResultDispatch', 'SPAS_RUN', 'DISPID_SDKSetLongValue',
    'DISPID_SRCEEnginePrivate', 'SSSPTRelativeToEnd',
    'SpeechAudioFormatGUIDText', 'DISPID_SPERequiredConfidence',
    'SASRun', 'SPEI_INTERFERENCE', 'DISPID_SAFSetWaveFormatEx',
    'DISPID_SRCERecognizerStateChange', 'SpeechPropertyResourceUsage',
    'SpeechRuleState', 'SREPhraseStart', 'SPEI_MAX_SR',
    'SRERecoOtherContext', 'DISPID_SRCESoundEnd', 'SPAUDIOSTATUS',
    'DISPID_SPERetainedStreamOffset', 'SpeechTokenValueCLSID',
    'SpeechRuleAttributes', 'SPVISEMES', 'SRAExport',
    'SSTTTextBuffer', 'DISPID_SPISaveToMemory',
    'DISPID_SVSLastBookmark', 'SVP_9', 'SPINTERFERENCE_NOSIGNAL',
    'DISPID_SPAStartElementInResult', 'SREStreamStart',
    'SVESentenceBoundary', '__MIDL___MIDL_itf_sapi_0000_0020_0001',
    'eLEXTYPE_PRIVATE20', 'SPPS_NotOverriden',
    'DISPID_SRRAudioFormat', 'DISPID_SpeechPhraseProperty',
    'ISpeechPhraseReplacement', 'ISpeechWaveFormatEx',
    'DISPID_SRGRules', 'SpeechPropertyResponseSpeed',
    'DISPID_SVVoice', 'ISpStreamFormat',
    'DISPID_SPIRetainedSizeBytes', 'ISpSerializeState',
    'DISPID_SGRAttributes', 'SRSEIsSpeaking',
    'ISpeechObjectTokenCategory', 'SpeechWordPronounceable',
    'ISpeechPhraseElements', 'DISPID_SLAddPronunciation',
    'DISPID_SLRemovePronunciation', 'tagSTATSTG', 'SASClosed',
    'DISPID_SPRuleName', 'SpeechRecognizerState',
    'IInternetSecurityManager', 'DISPID_SBSSeek', 'SPSMF_UPS',
    'DISPID_SPPName', 'DISPID_SASCurrentDevicePosition',
    'SpeechGrammarTagUnlimitedDictation', 'DISPID_SBSFormat',
    'ISpVoice', 'SPWT_PRONUNCIATION', 'DISPID_SVSkip',
    'ISpeechRecoGrammar', 'DISPID_SVSCurrentStreamNumber',
    'SAFTCCITT_uLaw_44kHzMono', 'SAFT12kHz16BitStereo',
    'SpeechAllElements', 'ISpObjectToken', 'eLEXTYPE_APP',
    'SPPS_Noncontent', 'STSF_FlagCreate', 'DISPID_SOTCSetId',
    'DISPID_SRGDictationUnload', 'DISPID_SMSAMMHandle', 'SPAO_NONE',
    'SREHypothesis', 'DISPID_SPCIdToPhone',
    'DISPID_SpeechRecognizerStatus', 'SRAONone',
    'SPINTERFERENCE_NOISE', 'SSFMCreateForWrite',
    'DISPID_SRSCurrentStreamPosition', 'DISPID_SPIReplacements',
    'DISPID_SpeechLexicon', 'SPWORDPRONUNCIATIONLIST',
    'SPPS_RESERVED1', 'DISPID_SPRuleConfidence',
    'SPINTERFERENCE_LATENCY_TRUNCATE_BEGIN', 'ISpXMLRecoResult',
    'SVP_6', 'SPPROPERTYINFO', 'DISPID_SLWPronunciations',
    'SPEI_PHONEME', 'SpeechSpecialTransitionType',
    'SPFM_OPEN_READONLY', 'DISPID_SGRId', 'SPEI_MAX_TTS',
    'DISPID_SVSInputWordLength', 'SDA_Two_Trailing_Spaces',
    'SECFIgnoreCase', 'SPWORDTYPE', 'SAFT12kHz16BitMono', 'SITooSlow',
    'SPPS_Interjection', 'SPEI_MIN_SR', 'SPBO_AHEAD',
    'SPSERIALIZEDPHRASE', 'SP_VISEME_5', 'DISPID_SpeechPhraseRules',
    'SpMemoryStream', 'SPPHRASE', 'DISPID_SRIsUISupported',
    'DISPID_SRRTimes', 'eLEXTYPE_PRIVATE17', 'SDTAll',
    'DISPID_SRRAudio', 'SGSDisabled', 'DISPID_SPEEngineConfidence',
    'ISpMMSysAudio', 'DISPID_SRCRecognizer', 'SDA_No_Trailing_Space',
    'ISpeechLexicon', 'SpeechPropertyNormalConfidenceThreshold',
    'SpWaveFormatEx', 'DISPID_SRCERecognitionForOtherContext',
    'DISPID_SpeechLexiconPronunciation',
    'DISPID_SOTRemoveStorageFileName', 'SPLEXICONTYPE',
    'ISpeechRecoResult', 'DISPID_SRCERequestUI',
    'DISPID_SGRSTPropertyValue', 'SPSUnknown', 'SPFM_OPEN_READWRITE',
    'UINT_PTR', 'SpeechUserTraining', 'DISPID_SpeechMMSysAudio',
    'SPEI_ACTIVE_CATEGORY_CHANGED', 'SVEPrivate',
    'SPSMF_SRGS_SAPIPROPERTIES', 'DISPID_SRCESoundStart', 'SVSFIsXML',
    'SPRULE', 'SDTReplacement', 'eWORDTYPE_ADDED', 'SPPHRASERULE',
    'IInternetSecurityMgrSite', 'ISpeechMemoryStream',
    'SRAInterpreter', 'DISPID_SRCEBookmark', 'eLEXTYPE_PRIVATE15',
    'SPEI_RESERVED6', 'SAFTGSM610_44kHzMono', 'ISpeechObjectToken',
    'SRSInactiveWithPurge', 'SPEI_FALSE_RECOGNITION',
    'SPPHRASEELEMENT', 'SP_VISEME_13', 'DISPID_SGRSTText',
    'ISpNotifySink', 'DISPID_SWFEExtraData', 'SPAS_PAUSE',
    'SGDSInactive', 'SWPKnownWordPronounceable',
    'eLEXTYPE_LETTERTOSOUND', 'SpeechAudioState', 'SVP_10',
    'DISPID_SABIEventBias', 'SRESoundStart', 'ISpeechPhraseAlternate',
    'SPBOOKMARKOPTIONS', 'SpeechDiscardType', 'SPVOICESTATUS',
    'SPSNotOverriden', 'ISpPhoneConverter', 'SAFTADPCM_44kHzMono',
    'SpeechRegistryUserRoot', 'DISPID_SGRSTsCount',
    'SpeechCategoryPhoneConverters',
    'DISPID_SpeechGrammarRuleStateTransition', 'SP_VISEME_3',
    'SPAO_RETAIN_AUDIO', 'DISPID_SAVolume',
    'DISPID_SRCSetAdaptationData', 'SpUnCompressedLexicon',
    'SGSEnabled', 'SPRECOCONTEXTSTATUS',
    'SPWP_UNKNOWN_WORD_PRONOUNCEABLE', 'SVF_Stressed',
    'SAFT16kHz8BitStereo', 'SPAUDIOOPTIONS',
    'DISPID_SDKSetBinaryValue', 'DISPID_SPEAudioStreamOffset',
    'DISPID_SpeechPhraseElements', 'SpMMAudioOut',
    'SPINTERFERENCE_TOOSLOW', 'SASStop', 'DISPID_SPRuleFirstElement',
    'SDKLDefaultLocation', 'SpeechAudioProperties',
    'Speech_Default_Weight', 'DISPID_SDKSetStringValue', 'SINone',
    'DISPID_SPEDisplayAttributes', 'SP_VISEME_6', 'ISpEventSink',
    'ISpeechBaseStream', 'SpeechStreamSeekPositionType',
    'ISpRecognizer', 'SECFEmulateResult', 'SpeechFormatType',
    'SpeechPartOfSpeech', 'eLEXTYPE_RESERVED6'
]

