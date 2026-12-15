import React, { useState, useEffect } from 'react';
import { api } from '../services/api';
import { mcAudio } from '../utils/minecraftAudio';
import { useMinecraftTheme } from '../theme/minecraft/MinecraftThemeProvider';
import { MinecraftButton } from '../components/minecraft/MinecraftButtons';
import { MinecraftPanel, GrassPanelHeader, MinecraftModal } from '../components/minecraft/MinecraftPanels';
import { PixelInput, PixelTextarea } from '../components/minecraft/MinecraftForms';
import { PixelIcon, PixelIconName } from '../components/minecraft/PixelIcon';
import { McBadge } from '../components/minecraft/McBadge';

export const FileExplorer: React.FC = () => {
  const { pushToast } = useMinecraftTheme();
  const [currentPath, setCurrentPath] = useState('');
  const [entries, setEntries] = useState<any[]>([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedFile, setSelectedFile] = useState<any | null>(null);
  const [fileContent, setFileContent] = useState<string>('');
  const [isLoading, setIsLoading] = useState(false);

  const [showNewFolder, setShowNewFolder] = useState(false);
  const [newFolderName, setNewFolderName] = useState('');
  const [showNewFile, setShowNewFile] = useState(false);
  const [newFileName, setNewFileName] = useState('');
  const [newFileContent, setNewFileContent] = useState('');

  const notify = (title: string, subtitle: string, ok: boolean) => {
    pushToast({ title, subtitle, variant: ok ? 'emerald' : 'redstone' });
  };

  const loadDirectory = async (path?: string) => {
    setIsLoading(true);
    try {
      const targetPath = path !== undefined ? path : 'data/ChaseAI';
      const res = await api.fileOp({ operation: 'list', path: targetPath });
      if (res.success) {
        setCurrentPath(res.path);
        setEntries(res.entries || []);
      } else {
        notify('Folder Error', res.message, false);
      }
    } catch (e: any) {
      notify('Folder Error', e.message, false);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadDirectory('data/ChaseAI');
  }, []);

  const handleEntryClick = (entry: any) => {
    mcAudio.playPop();
    const fullPath = `${currentPath}/${entry.name}`.replace(/\\/g, '/');
    if (entry.is_dir) {
      loadDirectory(fullPath);
      setSelectedFile(null);
      setFileContent('');
    } else {
      handleReadFile(fullPath, entry.name);
    }
  };

  const handleNavigateUp = () => {
    mcAudio.playClick();
    if (!currentPath || currentPath === 'data' || currentPath === '.') return;
    const parts = currentPath.split('/');
    parts.pop();
    loadDirectory(parts.join('/') || '.');
    setSelectedFile(null);
  };

  const handleReadFile = async (path: string, filename: string) => {
    try {
      const res = await api.fileOp({ operation: 'read', path });
      if (res.success) {
        setSelectedFile({ path, filename });
        setFileContent(res.content || '');
      } else {
        notify('Read Error', res.message, false);
      }
    } catch (e: any) {
      notify('Read Error', e.message, false);
    }
  };

  const handleSaveFileContent = async () => {
    if (!selectedFile) return;
    try {
      const res = await api.fileOp({ operation: 'write', path: selectedFile.path, content: fileContent });
      if (res.success) {
        mcAudio.playLevelUp();
        notify('Book Saved', selectedFile.filename, true);
      } else {
        notify('Save Error', res.message, false);
      }
    } catch (e: any) {
      notify('Save Error', e.message, false);
    }
  };

  const handleDelete = async (entry: any) => {
    if (!confirm(`Delete "${entry.name}"?`)) return;
    const fullPath = `${currentPath}/${entry.name}`;
    try {
      const res = await api.fileOp({ operation: 'delete', path: fullPath });
      if (res.success) {
        notify('Deleted', entry.name, true);
        if (selectedFile?.filename === entry.name) {
          setSelectedFile(null);
          setFileContent('');
        }
        loadDirectory(currentPath);
      } else {
        notify('Delete Error', res.message, false);
      }
    } catch (e: any) {
      notify('Delete Error', e.message, false);
    }
  };

  const getEntryPixelIcon = (entry: any): PixelIconName => {
    if (entry.is_dir) return 'chest';
    const ext = entry.name.split('.').pop()?.toLowerCase() || '';
    if (['mp3', 'wav', 'ogg', 'flac'].includes(ext)) return 'disc';
    if (['zip', 'rar', '7z', 'tar'].includes(ext)) return 'bookshelf';
    if (['png', 'jpg', 'jpeg', 'gif', 'svg'].includes(ext)) return 'diamond';
    return 'written-book';
  };

  const filteredEntries = entries.filter((e) =>
    e.name.toLowerCase().includes(searchQuery.toLowerCase())
  );

  return (
    <div className="h-full overflow-y-auto mc-stone-bg p-4 lg:p-5 space-y-4 font-mc select-none">
      <GrassPanelHeader
        title="MINECRAFT STORAGE CHEST — FILE EXPLORER"
        subtitle="Chests for folders, Written Books for documents, Music Discs for audio"
        pixelIcon="chest"
        right={<McBadge variant="gold">{entries.length} ITEMS</McBadge>}
      />

      {/* Breadcrumbs & Actions */}
      <div className="mc-tex-dark-stone mc-border-stone p-2.5 flex flex-wrap items-center justify-between gap-2.5">
        <div className="flex items-center gap-2 flex-1 min-w-[220px]">
          <MinecraftButton variant="stone" size="sm" pixelIcon="arrow-left" onClick={handleNavigateUp}>
            UP
          </MinecraftButton>
          <div className="flex-1 bg-[#141917] border-2 border-[#686868] px-3 py-1.5 text-[13px] text-[#00CDE8] truncate">
            {currentPath || 'data/ChaseAI'}
          </div>
        </div>
        <div className="flex items-center gap-2 flex-wrap">
          <MinecraftButton variant="wood" size="sm" pixelIcon="chest" onClick={() => setShowNewFolder(true)}>
            + CHEST
          </MinecraftButton>
          <MinecraftButton variant="grass" size="sm" pixelIcon="plus" onClick={() => setShowNewFile(true)}>
            + BOOK
          </MinecraftButton>
          <MinecraftButton
            variant="diamond"
            size="sm"
            onClick={async () => {
              const res = await api.organizeFolder(currentPath);
              notify('Auto-Sort', res.message, res.success);
              if (res.success) loadDirectory(currentPath);
            }}
          >
            AUTO-SORT
          </MinecraftButton>
          <MinecraftButton variant="stone" size="sm" pixelIcon="refresh" onClick={() => loadDirectory(currentPath)}>
            REFRESH
          </MinecraftButton>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
        <div className="lg:col-span-7">
          <MinecraftPanel
            title="Storage Chest Slots"
            pixelIcon="chest"
            surface="oak"
            headerStyle="wood"
            headerRight={
              <div className="w-40">
                <PixelInput
                  placeholder="Search..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="py-1 text-[12px]"
                />
              </div>
            }
          >
            {isLoading ? (
              <div className="text-center py-10 text-[14px] text-[#F5F5F5]">Opening chest...</div>
            ) : filteredEntries.length === 0 ? (
              <div className="text-center py-10 text-[13px] text-[#F5F5F5] bg-[#141917]/50 border-2 border-[#141917] p-6">
                Chest is empty. Use "+ CHEST" or "+ BOOK" to create items.
              </div>
            ) : (
              <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-2.5 max-h-[440px] overflow-y-auto pr-1">
                {filteredEntries.map((entry, idx) => {
                  const isSelected = selectedFile?.filename === entry.name;
                  return (
                    <div
                      key={idx}
                      onClick={() => handleEntryClick(entry)}
                      className={`p-2.5 flex flex-col items-center justify-center text-center cursor-pointer border-2 border-[#141917] ${
                        isSelected
                          ? 'mc-tex-grass-top shadow-[inset_2px_2px_0_#92E72C]'
                          : 'bg-[#252B29] hover:bg-[#333c39] shadow-[inset_2px_2px_0_#686868,inset_-2px_-2px_0_#141917]'
                      }`}
                    >
                      <div className="w-11 h-11 mc-tex-inventory-slot border-2 border-[#141917] flex items-center justify-center mb-1.5">
                        <PixelIcon name={getEntryPixelIcon(entry)} size={24} />
                      </div>
                      <span className="text-[12px] font-bold text-[#F5F5F5] truncate max-w-full">
                        {entry.name}
                      </span>
                      <span className="text-[11px] text-[#C6C6C6]">
                        {entry.is_dir ? 'CHEST' : `${(entry.size / 1024).toFixed(1)} KB`}
                      </span>
                      {!entry.is_dir && (
                        <MinecraftButton
                          variant="redstone"
                          size="xs"
                          pixelIcon="trash"
                          onClick={(e) => {
                            e.stopPropagation();
                            handleDelete(entry);
                          }}
                          className="mt-1.5"
                        />
                      )}
                    </div>
                  );
                })}
              </div>
            )}
          </MinecraftPanel>
        </div>

        <div className="lg:col-span-5">
          <MinecraftPanel
            title={selectedFile ? `Lectern: ${selectedFile.filename}` : 'Lectern Book Reader'}
            subtitle={selectedFile ? selectedFile.path : 'Select a document to view or edit'}
            pixelIcon="written-book"
            headerRight={
              selectedFile && (
                <MinecraftButton variant="grass" size="xs" pixelIcon="save" onClick={handleSaveFileContent}>
                  SAVE
                </MinecraftButton>
              )
            }
          >
            {selectedFile ? (
              <div className="space-y-2.5">
                <PixelTextarea
                  value={fileContent}
                  onChange={(e) => setFileContent(e.target.value)}
                  rows={14}
                  className="text-[13px] leading-relaxed"
                />
                <div className="flex justify-between text-[12px] text-[#C6C6C6]">
                  <span>Lines: {fileContent.split('\n').length}</span>
                  <span>Chars: {fileContent.length}</span>
                </div>
              </div>
            ) : (
              <div className="text-center py-20 text-[13px] text-[#C6C6C6] bg-[#141917] border-2 border-[#686868] p-6">
                Select any Written Book from the chest to read and edit on the lectern.
              </div>
            )}
          </MinecraftPanel>
        </div>
      </div>

      <MinecraftModal open={showNewFolder} onClose={() => setShowNewFolder(false)} title="Create New Chest (Folder)" pixelIcon="chest">
        <form
          onSubmit={async (e) => {
            e.preventDefault();
            if (!newFolderName.trim()) return;
            const res = await api.fileOp({ operation: 'create_dir', path: `${currentPath}/${newFolderName.trim()}` });
            if (res.success) {
              setShowNewFolder(false);
              setNewFolderName('');
              loadDirectory(currentPath);
            }
          }}
          className="space-y-3"
        >
          <PixelInput autoFocus label="Folder Name" value={newFolderName} onChange={(e) => setNewFolderName(e.target.value)} />
          <div className="flex justify-end gap-2">
            <MinecraftButton variant="stone" onClick={() => setShowNewFolder(false)}>CANCEL</MinecraftButton>
            <MinecraftButton variant="grass" type="submit">CREATE</MinecraftButton>
          </div>
        </form>
      </MinecraftModal>

      <MinecraftModal open={showNewFile} onClose={() => setShowNewFile(false)} title="Write New Book (File)" pixelIcon="written-book">
        <form
          onSubmit={async (e) => {
            e.preventDefault();
            if (!newFileName.trim()) return;
            const res = await api.fileOp({
              operation: 'write',
              path: `${currentPath}/${newFileName.trim()}`,
              content: newFileContent,
            });
            if (res.success) {
              setShowNewFile(false);
              setNewFileName('');
              setNewFileContent('');
              loadDirectory(currentPath);
            }
          }}
          className="space-y-3"
        >
          <PixelInput autoFocus label="File Name" value={newFileName} onChange={(e) => setNewFileName(e.target.value)} />
          <PixelTextarea label="Content" rows={5} value={newFileContent} onChange={(e) => setNewFileContent(e.target.value)} />
          <div className="flex justify-end gap-2">
            <MinecraftButton variant="stone" onClick={() => setShowNewFile(false)}>CANCEL</MinecraftButton>
            <MinecraftButton variant="grass" type="submit">SAVE BOOK</MinecraftButton>
          </div>
        </form>
      </MinecraftModal>
    </div>
  );
};
