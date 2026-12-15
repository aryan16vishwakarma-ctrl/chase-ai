import React, { useState } from 'react';
import { api } from '../services/api';
import { mcAudio } from '../utils/minecraftAudio';
import { useMinecraftTheme } from '../theme/minecraft/MinecraftThemeProvider';
import { MinecraftButton } from '../components/minecraft/MinecraftButtons';
import { MinecraftPanel, GrassPanelHeader } from '../components/minecraft/MinecraftPanels';
import { PixelInput } from '../components/minecraft/MinecraftForms';
import { McBadge } from '../components/minecraft/McBadge';

export const DocumentAssistant: React.FC = () => {
  const { pushToast } = useMinecraftTheme();
  const [filePathInput, setFilePathInput] = useState('');
  const [docData, setDocData] = useState<any | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  const handleProcessDoc = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!filePathInput.trim()) return;

    mcAudio.playClick();
    setIsLoading(true);
    setDocData(null);
    try {
      const res = await api.readDocument(filePathInput.trim());
      if (res.success) {
        mcAudio.playLevelUp();
        setDocData(res);
        pushToast({ title: 'Document Parsed', subtitle: res.metadata.filename, variant: 'emerald' });
      } else {
        pushToast({ title: 'Parse Failed', subtitle: res.message, variant: 'redstone' });
      }
    } catch (e: any) {
      pushToast({ title: 'Error', subtitle: e.message, variant: 'redstone' });
    } finally {
      setIsLoading(false);
    }
  };

  const handleExportSummary = () => {
    if (!docData) return;
    mcAudio.playClick();
    const summaryText =
      `# CHASE Document Summary: ${docData.metadata.filename}\n\n` +
      `Total Words: ${docData.summary.total_words}\n` +
      `Pages/Sections: ${docData.metadata.pages_or_rows}\n` +
      `Read Time: ~${docData.summary.estimated_read_time_min} min\n\n` +
      `## Executive Summary\n${docData.summary.executive_summary}\n\n` +
      `## Key Highlights\n` +
      docData.summary.key_excerpts.map((ex: string, i: number) => `### Excerpt ${i + 1}\n${ex}\n`).join('\n');

    const blob = new Blob([summaryText], { type: 'text/markdown' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${docData.metadata.filename}_summary.md`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="h-full overflow-y-auto mc-stone-bg p-4 lg:p-5 space-y-4 font-mc select-none">
      <GrassPanelHeader
        title="ENCHANTING LIBRARY — DOCUMENT ASSISTANT"
        subtitle="Offline reader & summarizer for PDF, DOCX, XLSX, CSV, and TXT documents"
        pixelIcon="bookshelf"
        right={<McBadge variant="purple">LVL 30 LIBRARY</McBadge>}
      />

      <MinecraftPanel title="Select Document Scroll" pixelIcon="written-book">
        <form onSubmit={handleProcessDoc} className="space-y-3">
          <div className="flex flex-col sm:flex-row gap-2.5">
            <PixelInput
              value={filePathInput}
              onChange={(e) => setFilePathInput(e.target.value)}
              placeholder="Enter file path (e.g. README.md or backend/requirements.txt)..."
            />
            <MinecraftButton
              variant="grass"
              type="submit"
              pixelIcon="enchanted-book"
              disabled={isLoading || !filePathInput.trim()}
              className="shrink-0"
            >
              {isLoading ? 'READING...' : 'PARSE & SUMMARIZE'}
            </MinecraftButton>
          </div>

          <div className="flex flex-wrap items-center gap-2 text-[12px]">
            <span className="text-[#92E72C] font-bold">QUICK FILES:</span>
            {['README.md', 'backend/requirements.txt'].map((sample) => (
              <MinecraftButton
                key={sample}
                size="xs"
                variant="stone"
                onClick={() => setFilePathInput(sample)}
              >
                {sample}
              </MinecraftButton>
            ))}
          </div>
        </form>
      </MinecraftPanel>

      {docData && (
        <div className="space-y-4">
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
            <MinecraftPanel surface="cobblestone">
              <div className="text-[11px] text-[#C6C6C6]">DOCUMENT</div>
              <div className="text-[14px] font-bold text-[#F5F5F5] truncate mt-1">{docData.metadata.filename}</div>
              <div className="text-[12px] text-[#00CDE8]">{docData.metadata.extension}</div>
            </MinecraftPanel>
            <MinecraftPanel surface="cobblestone">
              <div className="text-[11px] text-[#C6C6C6]">TOTAL WORDS</div>
              <div className="text-[16px] font-bold text-[#92E72C] mt-1">{docData.summary.total_words?.toLocaleString()}</div>
              <div className="text-[12px] text-[#C6C6C6]">{docData.metadata.size_kb} KB</div>
            </MinecraftPanel>
            <MinecraftPanel surface="cobblestone">
              <div className="text-[11px] text-[#C6C6C6]">SECTIONS / ROWS</div>
              <div className="text-[16px] font-bold text-[#F5F5F5] mt-1">{docData.metadata.pages_or_rows}</div>
              <div className="text-[12px] text-[#C6C6C6]">Extracted blocks</div>
            </MinecraftPanel>
            <MinecraftPanel surface="cobblestone">
              <div className="text-[11px] text-[#C6C6C6]">READ TIME</div>
              <div className="text-[16px] font-bold text-[#EBC33F] mt-1">~{docData.summary.estimated_read_time_min} MIN</div>
              <div className="text-[12px] text-[#EBC33F]">Local scan</div>
            </MinecraftPanel>
          </div>

          <MinecraftPanel
            title="Executive Summary Scroll"
            pixelIcon="enchanted-book"
            surface="oak"
            headerStyle="wood"
            headerRight={
              <MinecraftButton variant="grass" size="xs" pixelIcon="save" onClick={handleExportSummary}>
                EXPORT .MD
              </MinecraftButton>
            }
          >
            <div className="bg-[#141917] border-2 border-[#5c3c1e] p-4 text-[14px] text-[#F5F5F5] whitespace-pre-line leading-relaxed">
              {docData.summary.executive_summary}
            </div>
          </MinecraftPanel>
        </div>
      )}
    </div>
  );
};
