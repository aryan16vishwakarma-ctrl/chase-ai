import React, { useState, useEffect } from 'react';
import {
  History,
  MessageSquare,
  Search,
  Trash2,
  Calendar,
  Clock,
  ArrowRight,
  Bot,
  User,
} from 'lucide-react';
import { api } from '../services/api';
import { Conversation, Message } from '../types';
import { useApp } from '../store/AppContext';
import { mcAudio } from '../utils/minecraftAudio';
import { McButton } from '../components/minecraft/McButton';
import { McStonePanel } from '../components/minecraft/McStonePanel';
import { McWoodPanel } from '../components/minecraft/McWoodPanel';
import { McBadge } from '../components/minecraft/McBadge';

export const ConversationHistory: React.FC = () => {
  const { setActivePage } = useApp();
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [selectedConvId, setSelectedConvId] = useState<string | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const loadConversations = async () => {
    setIsLoading(true);
    try {
      const data = await api.listConversations();
      setConversations(data);
      if (data.length > 0 && !selectedConvId) {
        handleSelectConv(data[0].id);
      }
    } catch (e) {
      console.warn(e);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadConversations();
  }, []);

  const handleSelectConv = async (id: string) => {
    mcAudio.playPop();
    setSelectedConvId(id);
    try {
      const data = await api.getConversation(id);
      setMessages(data.messages || []);
    } catch (e) {
      console.warn(e);
    }
  };

  const handleDeleteConv = async (id: string, e: React.MouseEvent) => {
    e.stopPropagation();
    if (!confirm('Burn this archived dialogue book?')) return;
    mcAudio.playClick();
    try {
      await api.deleteConversation(id);
      if (selectedConvId === id) {
        setSelectedConvId(null);
        setMessages([]);
      }
      loadConversations();
    } catch (e) {
      console.warn(e);
    }
  };

  const handleClearAll = async () => {
    if (!confirm('Permanently wipe ALL conversation archive books?')) return;
    mcAudio.playClick();
    try {
      await api.clearAllConversations();
      setConversations([]);
      setSelectedConvId(null);
      setMessages([]);
    } catch (e) {
      console.warn(e);
    }
  };

  const filteredConversations = conversations.filter((c) =>
    c.title.toLowerCase().includes(searchQuery.toLowerCase())
  );

  return (
    <div className="h-[calc(100vh-3.5rem)] flex flex-col p-5 space-y-4 max-w-7xl mx-auto overflow-hidden font-mono select-none">
      {/* Title Bar: Library Archive Header */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3 bg-[#23252a] border-4 border-[#181a1d] p-3 shadow-md">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-[#7a532d] border-2 border-t-[#a67440] border-l-[#a67440] border-b-[#452b14] border-r-[#452b14] flex items-center justify-center text-xl shadow">
            📚
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h2 className="text-sm font-black text-white uppercase tracking-wider">
                Minecraft Library & Dialogue Archives
              </h2>
              <McBadge variant="stone">{conversations.length} BOOKS</McBadge>
            </div>
            <p className="text-[10px] text-slate-400">
              Review and inspect historical voice and chat transcripts with GOKU
            </p>
          </div>
        </div>

        {conversations.length > 0 && (
          <McButton variant="red" size="sm" onClick={handleClearAll} icon={<Trash2 className="w-3.5 h-3.5" />}>
            WIPE ARCHIVES
          </McButton>
        )}
      </div>

      {/* Two-Column Layout: Bookshelf List + Open Book View */}
      <div className="flex-1 grid grid-cols-1 lg:grid-cols-12 gap-5 overflow-hidden">
        {/* Left Column: Bookshelf List (4 Cols) */}
        <div className="lg:col-span-4 flex flex-col overflow-hidden bg-[#292929] border-4 border-t-[#767e88] border-l-[#767e88] border-b-[#1e2024] border-r-[#1e2024] shadow">
          {/* Search Box */}
          <div className="p-2.5 bg-[#1e2024] border-b-2 border-[#3b3f46]">
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search archived books..."
              className="w-full bg-[#181a1d] border-2 border-[#50545c] text-white text-xs px-2.5 py-1 outline-none focus:border-[#55AA33]"
            />
          </div>

          <div className="flex-1 overflow-y-auto p-2 space-y-1.5">
            {filteredConversations.length === 0 ? (
              <div className="p-8 text-center text-xs text-slate-400 italic">
                No past conversation records found.
              </div>
            ) : (
              filteredConversations.map((c) => {
                const isSelected = selectedConvId === c.id;
                return (
                  <div
                    key={c.id}
                    onClick={() => handleSelectConv(c.id)}
                    className={`p-2.5 border-2 cursor-pointer flex items-center justify-between group text-xs select-none transition ${
                      isSelected
                        ? 'bg-[#3b8526]/40 border-[#77dd44] text-white shadow'
                        : 'bg-[#33353b] hover:bg-[#3f434a] border-t-[#50545c] border-l-[#50545c] border-b-[#181a1d] border-r-[#181a1d] text-slate-300'
                    }`}
                  >
                    <div className="truncate mr-2">
                      <div className="flex items-center gap-1.5 truncate">
                        <span>📕</span>
                        <h4 className="font-bold truncate text-xs uppercase">{c.title}</h4>
                      </div>
                      <span className="text-[9px] text-slate-400 font-mono block mt-0.5">
                        {c.created_at?.slice(0, 10)} • {c.message_count || 0} msgs
                      </span>
                    </div>

                    <button
                      onClick={(e) => handleDeleteConv(c.id, e)}
                      className="p-1 bg-[#a32222] text-white opacity-0 group-hover:opacity-100 hover:bg-[#bb2828] border border-[#e65c5c] transition"
                      title="Delete Book"
                    >
                      <Trash2 className="w-3 h-3" />
                    </button>
                  </div>
                );
              })
            )}
          </div>
        </div>

        {/* Right Column: Open Transcript (8 Cols) */}
        <div className="lg:col-span-8 flex flex-col overflow-hidden bg-[#805A2B] border-4 border-t-[#a87943] border-l-[#a87943] border-b-[#452b14] border-r-[#452b14] shadow">
          <div className="p-3 bg-[#5a3b1f] border-b-2 border-[#382412] flex items-center justify-between text-xs text-amber-100">
            <span className="font-black uppercase flex items-center gap-2">
              <span>📖 Open Archive Transcript</span>
            </span>

            {selectedConvId && (
              <McButton variant="wood" size="sm" onClick={() => setActivePage('talk')} icon={<ArrowRight className="w-3.5 h-3.5" />}>
                CONTINUE IN DIALOGUE
              </McButton>
            )}
          </div>

          <div className="flex-1 overflow-y-auto p-4 space-y-3 bg-[#452b14]/70">
            {!selectedConvId || messages.length === 0 ? (
              <div className="text-center py-20 text-xs text-amber-200/60 border border-dashed border-amber-900 p-6">
                Select an archived dialogue book from the bookshelf on the left.
              </div>
            ) : (
              messages.map((m, idx) => {
                const isUser = m.role === 'user';
                return (
                  <div
                    key={idx}
                    className={`p-3 border-2 text-xs leading-relaxed ${
                      isUser
                        ? 'bg-[#5a3b1f] border-[#a67440] text-amber-100 ml-8'
                        : 'bg-[#292929] border-[#767e88] text-white mr-8'
                    }`}
                  >
                    <div className="flex items-center justify-between pb-1 mb-1.5 border-b border-black/30 text-[10px] font-bold">
                      <span className={isUser ? 'text-[#FFD700]' : 'text-[#00CFFF]'}>
                        {isUser ? '👤 STEVE' : '🌱 GOKU'}
                      </span>
                      <span className="text-slate-400">{m.created_at}</span>
                    </div>
                    <p className="whitespace-pre-wrap font-sans text-xs">{m.content}</p>
                  </div>
                );
              })
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
