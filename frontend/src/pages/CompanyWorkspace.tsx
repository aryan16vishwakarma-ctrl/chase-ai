import React, { useState, useEffect } from 'react';
import {
  Building2,
  Users,
  Plus,
  Edit,
  Trash2,
  Save,
  Search,
  CheckCircle2,
  AlertCircle,
  Briefcase,
} from 'lucide-react';
import { api } from '../services/api';
import { CompanyProfile, Customer } from '../types';
import { mcAudio } from '../utils/minecraftAudio';
import { McButton } from '../components/minecraft/McButton';
import { McStonePanel } from '../components/minecraft/McStonePanel';
import { McWoodPanel } from '../components/minecraft/McWoodPanel';
import { McBadge } from '../components/minecraft/McBadge';

export const CompanyWorkspace: React.FC = () => {
  const [activeTab, setActiveTab] = useState<'profile' | 'customers'>('profile');
  const [profile, setProfile] = useState<CompanyProfile | null>(null);
  const [customers, setCustomers] = useState<Customer[]>([]);
  const [searchCust, setSearchCust] = useState('');
  const [statusMsg, setStatusMsg] = useState<{ text: string; success: boolean } | null>(null);

  // Customer modal
  const [showCustModal, setShowCustModal] = useState(false);
  const [editingCustId, setEditingCustId] = useState<number | null>(null);
  const [custForm, setCustForm] = useState({
    name: '',
    email: '',
    phone: '',
    address: '',
    gstin: '',
    notes: '',
  });

  const showStatus = (text: string, success: boolean) => {
    setStatusMsg({ text, success });
    setTimeout(() => setStatusMsg(null), 3000);
  };

  const loadData = async () => {
    try {
      const [profData, custList] = await Promise.all([
        api.getCompanyProfile(),
        api.getCustomers(),
      ]);
      setProfile(profData);
      setCustomers(custList);
    } catch (e: any) {
      showStatus(e.message, false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleSaveProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!profile) return;
    mcAudio.playClick();
    try {
      const res = await api.updateCompanyProfile(profile);
      if (res.success) {
        mcAudio.playLevelUp();
        showStatus('Company profile updated successfully!', true);
      }
    } catch (e: any) {
      showStatus(e.message, false);
    }
  };

  const handleOpenAddCust = () => {
    mcAudio.playPop();
    setEditingCustId(null);
    setCustForm({ name: '', email: '', phone: '', address: '', gstin: '', notes: '' });
    setShowCustModal(true);
  };

  const handleOpenEditCust = (c: Customer) => {
    mcAudio.playPop();
    setEditingCustId(c.id);
    setCustForm({
      name: c.name,
      email: c.email || '',
      phone: c.phone || '',
      address: c.address || '',
      gstin: c.gstin || '',
      notes: c.notes || '',
    });
    setShowCustModal(true);
  };

  const handleSaveCustomer = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!custForm.name.trim()) return;

    mcAudio.playClick();
    try {
      if (editingCustId) {
        await api.updateCustomer(editingCustId, custForm);
        showStatus('Customer details updated!', true);
      } else {
        await api.createCustomer(custForm);
        showStatus('New customer added!', true);
      }
      mcAudio.playLevelUp();
      setShowCustModal(false);
      const custList = await api.getCustomers();
      setCustomers(custList);
    } catch (e: any) {
      showStatus(e.message, false);
    }
  };

  const handleDeleteCust = async (id: number, name: string) => {
    if (!confirm(`Delete customer "${name}"?`)) return;
    mcAudio.playClick();
    try {
      await api.deleteCustomer(id);
      showStatus(`Customer "${name}" deleted.`, true);
      const custList = await api.getCustomers();
      setCustomers(custList);
    } catch (e: any) {
      showStatus(e.message, false);
    }
  };

  const filteredCustomers = customers.filter(
    (c) =>
      c.name.toLowerCase().includes(searchCust.toLowerCase()) ||
      (c.email && c.email.toLowerCase().includes(searchCust.toLowerCase()))
  );

  return (
    <div className="p-5 space-y-5 max-w-7xl mx-auto overflow-y-auto max-h-[calc(100vh-3.5rem)] font-mono select-none">
      {/* Top Banner: Village Office Header */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3 bg-[#23252a] border-4 border-[#181a1d] p-3 shadow-md">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-[#7a532d] border-2 border-t-[#a67440] border-l-[#a67440] border-b-[#452b14] border-r-[#452b14] flex items-center justify-center text-xl shadow">
            🏛️
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h2 className="text-sm font-black text-white uppercase tracking-wider">
                Village Town Hall & CRM
              </h2>
              <McBadge variant="gold">{customers.length} CLIENTS</McBadge>
            </div>
            <p className="text-[10px] text-slate-400">
              Manage your registered legal entity, banking credentials, and client directory
            </p>
          </div>
        </div>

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
      </div>

      {/* Navigation Block Tabs */}
      <div className="flex gap-2">
        <McButton
          variant={activeTab === 'profile' ? 'green' : 'stone'}
          size="md"
          onClick={() => setActiveTab('profile')}
          icon={<Briefcase className="w-4 h-4" />}
        >
          COMPANY PROFILE & BANK INFO
        </McButton>
        <McButton
          variant={activeTab === 'customers' ? 'green' : 'stone'}
          size="md"
          onClick={() => setActiveTab('customers')}
          icon={<Users className="w-4 h-4" />}
        >
          CUSTOMER VILLAGERS ({customers.length})
        </McButton>
      </div>

      {/* 1. Company Profile Tab */}
      {activeTab === 'profile' && profile && (
        <McWoodPanel title="Official Company Profile (Oak Ledger)" icon="📜">
          <form onSubmit={handleSaveProfile} className="space-y-4 text-xs font-mono">
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-amber-100 font-bold uppercase text-[10px] mb-1">Company Legal Name</label>
                <input
                  type="text"
                  value={profile.name || ''}
                  onChange={(e) => setProfile({ ...profile, name: e.target.value })}
                  className="w-full bg-[#181a1d] border-2 border-[#50545c] px-3 py-2 text-white outline-none focus:border-[#55AA33]"
                />
              </div>

              <div>
                <label className="block text-amber-100 font-bold uppercase text-[10px] mb-1">Tax / GSTIN Number</label>
                <input
                  type="text"
                  value={profile.gstin || ''}
                  onChange={(e) => setProfile({ ...profile, gstin: e.target.value })}
                  className="w-full bg-[#181a1d] border-2 border-[#50545c] px-3 py-2 text-white outline-none focus:border-[#55AA33]"
                />
              </div>

              <div>
                <label className="block text-amber-100 font-bold uppercase text-[10px] mb-1">Contact Email</label>
                <input
                  type="email"
                  value={profile.email || ''}
                  onChange={(e) => setProfile({ ...profile, email: e.target.value })}
                  className="w-full bg-[#181a1d] border-2 border-[#50545c] px-3 py-2 text-white outline-none focus:border-[#55AA33]"
                />
              </div>

              <div>
                <label className="block text-amber-100 font-bold uppercase text-[10px] mb-1">Contact Phone</label>
                <input
                  type="text"
                  value={profile.phone || ''}
                  onChange={(e) => setProfile({ ...profile, phone: e.target.value })}
                  className="w-full bg-[#181a1d] border-2 border-[#50545c] px-3 py-2 text-white outline-none focus:border-[#55AA33]"
                />
              </div>

              <div className="sm:col-span-2">
                <label className="block text-amber-100 font-bold uppercase text-[10px] mb-1">Registered Address</label>
                <textarea
                  value={profile.address || ''}
                  onChange={(e) => setProfile({ ...profile, address: e.target.value })}
                  rows={2}
                  className="w-full bg-[#181a1d] border-2 border-[#50545c] px-3 py-2 text-white outline-none focus:border-[#55AA33] resize-none"
                />
              </div>

              <div>
                <label className="block text-amber-100 font-bold uppercase text-[10px] mb-1">Bank Account Number</label>
                <input
                  type="text"
                  value={profile.account_number || ''}
                  onChange={(e) => setProfile({ ...profile, account_number: e.target.value })}
                  className="w-full bg-[#181a1d] border-2 border-[#50545c] px-3 py-2 text-white outline-none focus:border-[#55AA33]"
                />
              </div>

              <div>
                <label className="block text-amber-100 font-bold uppercase text-[10px] mb-1">Bank IFSC / SWIFT Code</label>
                <input
                  type="text"
                  value={profile.ifsc_swift || ''}
                  onChange={(e) => setProfile({ ...profile, ifsc_swift: e.target.value })}
                  className="w-full bg-[#181a1d] border-2 border-[#50545c] px-3 py-2 text-white outline-none focus:border-[#55AA33]"
                />
              </div>
            </div>

            <div className="flex justify-end pt-2">
              <McButton variant="green" size="md" type="submit" icon={<Save className="w-4 h-4" />}>
                SAVE PROFILE
              </McButton>
            </div>
          </form>
        </McWoodPanel>
      )}

      {/* 2. Customer Villagers Tab */}
      {activeTab === 'customers' && (
        <McStonePanel
          title="Customer Villager Directory"
          icon="👥"
          headerAction={
            <div className="flex items-center gap-2">
              <input
                type="text"
                placeholder="Search clients..."
                value={searchCust}
                onChange={(e) => setSearchCust(e.target.value)}
                className="bg-[#181a1d] border border-[#50545c] text-white text-xs px-2 py-0.5 outline-none focus:border-[#55AA33] w-36"
              />
              <McButton variant="green" size="sm" onClick={handleOpenAddCust} icon={<Plus className="w-3.5 h-3.5" />}>
                + ADD CLIENT
              </McButton>
            </div>
          }
        >
          {filteredCustomers.length === 0 ? (
            <div className="text-center py-10 text-xs text-slate-400 border border-dashed border-[#3b3f46]">
              No clients found. Click '+ ADD CLIENT' to add a customer.
            </div>
          ) : (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
              {filteredCustomers.map((cust) => (
                <div
                  key={cust.id}
                  className="bg-[#1e2024] border-2 border-[#3b3f46] p-3 flex flex-col justify-between gap-2 shadow"
                >
                  <div className="flex items-start justify-between">
                    <div>
                      <h4 className="text-xs font-black text-white uppercase">{cust.name}</h4>
                      <p className="text-[10px] text-[#00CFFF]">{cust.email || 'No email'}</p>
                      <p className="text-[10px] text-slate-400">{cust.phone || 'No phone'}</p>
                    </div>
                    <span className="text-lg">🧑‍🌾</span>
                  </div>

                  <div className="flex justify-end gap-1.5 pt-2 border-t border-[#2b2e32]">
                    <McButton variant="stone" size="sm" onClick={() => handleOpenEditCust(cust)}>
                      EDIT
                    </McButton>
                    <McButton variant="red" size="sm" onClick={() => handleDeleteCust(cust.id, cust.name)}>
                      DELETE
                    </McButton>
                  </div>
                </div>
              ))}
            </div>
          )}
        </McStonePanel>
      )}

      {/* Modal: Customer Form */}
      {showCustModal && (
        <div className="fixed inset-0 z-50 bg-black/75 flex items-center justify-center p-4">
          <div className="max-w-md w-full bg-[#5a3b1f] border-4 border-[#a87943] p-4 text-amber-100 shadow-2xl space-y-3 font-mono">
            <h3 className="text-xs font-black uppercase text-white">
              {editingCustId ? 'Edit Client Details' : 'Register New Client'}
            </h3>
            <form onSubmit={handleSaveCustomer} className="space-y-3">
              <input
                type="text"
                placeholder="Client Name *"
                required
                value={custForm.name}
                onChange={(e) => setCustForm({ ...custForm, name: e.target.value })}
                className="w-full bg-[#181a1d] border-2 border-[#50545c] text-white text-xs px-2.5 py-1.5 outline-none focus:border-[#55AA33]"
              />
              <input
                type="email"
                placeholder="Email Address"
                value={custForm.email}
                onChange={(e) => setCustForm({ ...custForm, email: e.target.value })}
                className="w-full bg-[#181a1d] border-2 border-[#50545c] text-white text-xs px-2.5 py-1.5 outline-none focus:border-[#55AA33]"
              />
              <input
                type="text"
                placeholder="Phone Number"
                value={custForm.phone}
                onChange={(e) => setCustForm({ ...custForm, phone: e.target.value })}
                className="w-full bg-[#181a1d] border-2 border-[#50545c] text-white text-xs px-2.5 py-1.5 outline-none focus:border-[#55AA33]"
              />
              <textarea
                placeholder="Billing Address"
                value={custForm.address}
                onChange={(e) => setCustForm({ ...custForm, address: e.target.value })}
                rows={2}
                className="w-full bg-[#181a1d] border-2 border-[#50545c] text-white text-xs p-2 outline-none focus:border-[#55AA33] resize-none"
              />
              <div className="flex justify-end gap-2 pt-2">
                <McButton variant="stone" size="sm" type="button" onClick={() => setShowCustModal(false)}>
                  CANCEL
                </McButton>
                <McButton variant="green" size="sm" type="submit">
                  SAVE CLIENT
                </McButton>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
