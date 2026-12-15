import React, { useState, useEffect } from 'react';
import {
  Brain,
  Plus,
  Trash2,
  Edit,
  Download,
  Upload,
  Search,
  Database,
  CheckCircle2,
  AlertCircle,
  Save,
  Clock,
  Tag,
  Shield,
} from 'lucide-react';
import { api } from '../services/api';
import { MemoryItem } from '../types';
import { mcAudio } from '../utils/minecraftAudio';
import { McButton } from '../components/minecraft/McButton';
import { McStonePanel } from '../components/minecraft/McStonePanel';
import { McWoodPanel } from '../components/minecraft/McWoodPanel';
import { McBadge } from '../components/minecraft/McBadge';

export const MemoryManager: React.FC = () => {
  const [memories, setMemories] = useState<MemoryItem[]>([]);
  const [backups, setBackups] = useState<any[]>([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedCategory, setSelectedCategory] = useState<string>('');
  const [statusMsg, setStatusMsg] = useState<{ text: string; success: boolean } | null>(null);

  // Add/Edit Memory Modal
  const [showModal, setShowModal] = useState(false);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [formKey, setFormKey] = useState('');
  const [formVal, setFormVal] = useState('');
  const [formCat, setFormCat] = useState('preference');
  const [formImp, setFormImp] = useState(3);

  const showStatus = (text: string, success: boolean) => {
    setStatusMsg({ text, success });
    setTimeout(() => setStatusMsg(null), 3000);
  };

  const loadData = async () => {
    try {
      const [mems, bkps] = await Promise.all([
        api.getMemories(searchQuery || undefined, selectedCategory || undefined),
        api.listBackups(),
      ]);
      setMemories(mems);
      setBackups(bkps);
    } catch (e: any) {
      showStatus(e.message, false);
    }
  };

  useEffect(() => {
    loadData();
  }, [searchQuery, selectedCategory]);

  const handleOpenAdd = () => {
    mcAudio.playPop();
    setEditingId(null);
    setFormKey('');
    setFormVal('');
    setFormCat('preference');
    setFormImp(3);
    setShowModal(true);
  };

  const handleOpenEdit = (m: MemoryItem) => {
    mcAudio.playPop();
    setEditingId(m.id);
    setFormKey(m.key);
    setFormVal(m.value);
    setFormCat(m.category);
    setFormImp(m.importance);
    setShowModal(true);
  };

  const handleSaveMemory = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!formKey.trim() || !formVal.trim()) return;

    mcAudio.playClick();
    try {
      if (editingId) {
        await api.updateMemory(editingId, {
          key: formKey.trim(),
          value: formVal.trim(),
          category: formCat,
          importance: formImp,
        });
        showStatus('Memory item updated!', true);
      } else {
        await api.addMemory({
          key: formKey.trim(),
          value: formVal.trim(),
          category: formCat,
          importance: formImp,
        });
        showStatus('New fact inscribed into memory!', true);
      }
      mcAudio.playLevelUp();
      setShowModal(false);
      loadData();
    } catch (e: any) {
      showStatus(e.message, false);
    }
  };

  const handleDeleteMemory = async (id: number) => {
    if (!confirm('Erase this memory from the Book of Knowledge?')) return;
    mcAudio.playClick();
    try {
      await api.deleteMemory(id);
      showStatus('Memory erased.', true);
      loadData();
    } catch (e: any) {
      showStatus(e.message, false);
    }
  };

  const handleExportJSON = async () => {
    mcAudio.playClick();
    try {
      const data = await api.exportMemories();
      const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `goku_memories_export_${Date.now()}.json`;
      a.click();
      URL.revokeObjectURL(url);
    } catch (e: any) {
      showStatus(e.message, false);
    }
  };

  const handleCreateBackup = async () => {
    mcAudio.playClick();
    try {
      const res = await api.createBackup();
      if (res.success) {
        mcAudio.playLevelUp();
        showStatus(`Database backup created: ${res.filename}`, true);
        loadData();
      }
    } catch (e: any) {
      showStatus(e.message, false);
    }
  };

  const handleRestoreBackup = async (filename: string) => {
    if (!confirm(`Restore database from snapshot "${filename}"?`)) return;
    mcAudio.playClick();
    try {
      const res = await api.restoreBackup(filename);
      if (res.success) {
        mcAudio.playLevelUp();
        showStatus(res.message, true);
        loadData();
      } else {
        showStatus(res.message, false);
      }
    } catch (e: any) {
      showStatus(e.message, false);
    }
  };

  return (
    <div className="p-5 space-y-5 max-w-7xl mx-auto overflow-y-auto max-h-[calc(100vh-3.5rem)] font-mono select-none">
      {/* Top Banner: Book of Knowledge Header */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3 bg-[#23252a] border-4 border-[#181a1d] p-3 shadow-md">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-[#7a532d] border-2 border-t-[#a67440] border-l-[#a67440] border-b-[#452b14] border-r-[#452b14] flex items-center justify-center text-xl shadow">
            🧠
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h2 className="text-sm font-black text-white uppercase tracking-wider">
                Book of Knowledge (Persistent Memory)
              </h2>
              <McBadge variant="cyan">{memories.length} FACTS</McBadge>
            </div>
            <p className="text-[10px] text-slate-400">
              GOKU remembers your preferences, project details, and habits offline in SQLite
            </p>
          </div>
        </div>

        <div className="flex items-center space-x-2">
          {statusMsg && (
            <div
              className={`px-3 py-1.5 text-xs font-bold flex items-center gap-2 border-2 ${
                statusMsg.success
                  ? 'bg-[#181a1d] border-[#439b28] text-[#55AA33]'
                  : 'bg-[#181a1d] border-[#a32222] text-[#e65c5c]'
              }`}
            >
              {statusMsg.success ? <CheckCircle2 className="w-3.5 h-3.5" /> : <AlertCircle className="w-3.5 h-3.5" />}
              <span>{statusMsg.text}</span>
            </div>
          )}

          <McButton variant="wood" size="sm" onClick={handleExportJSON} icon={<Download className="w-3.5 h-3.5" />}>
            EXPORT JSON
          </McButton>
          <McButton variant="cyan" size="sm" onClick={handleCreateBackup} icon={<Database className="w-3.5 h-3.5" />}>
            BACKUP DB
          </McButton>
          <McButton variant="green" size="md" onClick={handleOpenAdd} icon={<Plus className="w-4 h-4" />}>
            + INSCRIBE FACT
          </McButton>
        </div>
      </div>

      {/* Category Filter Blocks */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-[#2b2e32] border-2 border-[#181a1d] p-2">
        <div className="flex items-center space-x-1.5">
          <span className="text-[10px] text-slate-400 font-bold uppercase">CATEGORY:</span>
          {['', 'preference', 'fact', 'system', 'work'].map((cat) => (
            <McButton
              key={cat}
              size="sm"
              variant={selectedCategory === cat ? 'green' : 'stone'}
              onClick={() => setSelectedCategory(cat)}
            >
              {cat ? cat.toUpperCase() : 'ALL FACTS'}
            </McButton>
          ))}
        </div>

        <div className="w-48 bg-[#181a1d] border-2 border-[#50545c] px-2 py-0.5 text-xs">
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search memory facts..."
            className="w-full bg-transparent text-white outline-none font-mono text-xs"
          />
        </div>
      </div>

      {/* Main Grid: Memory Items */}
      <McStonePanel title="Inscribed Memory Items" icon="📜">
        {memories.length === 0 ? (
          <div className="text-center py-12 text-xs text-slate-400 border border-dashed border-[#3b3f46]">
            No memory facts inscribed yet. Click '+ INSCRIBE FACT' or tell GOKU "remember that...".
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
            {memories.map((m) => (
              <div
                key={m.id}
                className="bg-[#1e2024] border-2 border-[#3b3f46] p-3 flex flex-col justify-between gap-2 shadow"
              >
                <div>
                  <div className="flex items-center justify-between mb-1">
                    <span className="text-[10px] font-bold text-[#00CFFF] uppercase">
                      🏷️ {m.category}
                    </span>
                    <span className="text-[9px] text-[#FFD700]">
                      {'⭐'.repeat(m.importance || 1)}
                    </span>
                  </div>
                  <h4 className="text-xs font-black text-white uppercase">{m.key}</h4>
                  <p className="text-xs text-slate-300 mt-1 whitespace-pre-wrap font-sans">{m.value}</p>
                </div>

                <div className="flex items-center justify-between pt-2 border-t border-[#2b2e32] text-[9px] text-slate-500">
                  <span>{m.updated_at?.slice(0, 10)}</span>
                  <div className="flex gap-1.5">
                    <button
                      onClick={() => handleOpenEdit(m)}
                      className="px-2 py-0.5 bg-[#4a4f56] hover:bg-[#596068] text-white border border-[#767e88]"
                    >
                      EDIT
                    </button>
                    <button
                      onClick={() => handleDeleteMemory(m.id)}
                      className="px-2 py-0.5 bg-[#a32222] hover:bg-[#bb2828] text-white border border-[#e65c5c]"
                    >
                      ERASE
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </McStonePanel>

      {/* Snapshots / Backups Panel */}
      {backups.length > 0 && (
        <McWoodPanel title="Database Snapshots (Safe Backups)" icon="💾">
          <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-2.5">
            {backups.map((b, idx) => (
              <div key={idx} className="bg-[#452b14] border border-[#2b180a] p-2.5 flex items-center justify-between">
                <div>
                  <span className="text-xs font-bold text-amber-100 block truncate">{b.filename}</span>
                  <span className="text-[9px] text-amber-300">{b.size_kb} KB • {b.created_at}</span>
                </div>
                <McButton variant="wood" size="sm" onClick={() => handleRestoreBackup(b.filename)}>
                  RESTORE
                </McButton>
              </div>
            ))}
          </div>
        </McWoodPanel>
      )}

      {/* Modal: Inscribe / Edit Memory */}
      {showModal && (
        <div className="fixed inset-0 z-50 bg-black/75 flex items-center justify-center p-4">
          <div className="max-w-md w-full bg-[#5a3b1f] border-4 border-[#a87943] p-4 text-amber-100 shadow-2xl space-y-3 font-mono">
            <h3 className="text-xs font-black uppercase text-white">
              {editingId ? 'Edit Memory Inscription' : 'Inscribe Fact into Knowledge Book'}
            </h3>
            <form onSubmit={handleSaveMemory} className="space-y-3">
              <div>
                <label className="text-[10px] font-bold uppercase text-amber-200 block mb-1">Fact Key *</label>
                <input
                  type="text"
                  placeholder="e.g. favorite_ide, primary_email..."
                  required
                  value={formKey}
                  onChange={(e) => setFormKey(e.target.value)}
                  className="w-full bg-[#181a1d] border-2 border-[#50545c] text-white text-xs px-2.5 py-1.5 outline-none focus:border-[#55AA33]"
                />
              </div>

              <div>
                <label className="text-[10px] font-bold uppercase text-amber-200 block mb-1">Fact Value / Information *</label>
                <textarea
                  placeholder="e.g. User prefers VS Code for Python development..."
                  required
                  value={formVal}
                  onChange={(e) => setFormVal(e.target.value)}
                  rows={3}
                  className="w-full bg-[#181a1d] border-2 border-[#50545c] text-white text-xs p-2.5 outline-none focus:border-[#55AA33] resize-none"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="text-[10px] font-bold uppercase text-amber-200 block mb-1">Category</label>
                  <select
                    value={formCat}
                    onChange={(e) => setFormCat(e.target.value)}
                    className="w-full bg-[#181a1d] border-2 border-[#50545c] text-white text-xs px-2 py-1.5 outline-none focus:border-[#55AA33]"
                  >
                    <option value="preference">Preference</option>
                    <option value="fact">Fact</option>
                    <option value="system">System</option>
                    <option value="work">Work</option>
                  </select>
                </div>

                <div>
                  <label className="text-[10px] font-bold uppercase text-amber-200 block mb-1">Importance (1-5)</label>
                  <input
                    type="number"
                    min={1}
                    max={5}
                    value={formImp}
                    onChange={(e) => setFormImp(Number(e.target.value))}
                    className="w-full bg-[#181a1d] border-2 border-[#50545c] text-white text-xs px-2 py-1.5 outline-none focus:border-[#55AA33]"
                  />
                </div>
              </div>

              <div className="flex justify-end gap-2 pt-2">
                <McButton variant="stone" size="sm" type="button" onClick={() => setShowModal(false)}>
                  CANCEL
                </McButton>
                <McButton variant="green" size="sm" type="submit">
                  SAVE FACT
                </McButton>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
