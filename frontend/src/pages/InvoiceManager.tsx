import React, { useState, useEffect } from 'react';
import {
  Receipt,
  Plus,
  Download,
  Search,
  DollarSign,
  TrendingUp,
  Clock,
  Trash2,
  FileCheck,
  CheckCircle2,
  AlertCircle,
  ExternalLink,
} from 'lucide-react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
} from 'recharts';
import { api } from '../services/api';
import { Invoice, Customer, InvoiceItem } from '../types';
import { mcAudio } from '../utils/minecraftAudio';
import { McButton } from '../components/minecraft/McButton';
import { McStonePanel } from '../components/minecraft/McStonePanel';
import { McWoodPanel } from '../components/minecraft/McWoodPanel';
import { McBadge } from '../components/minecraft/McBadge';

export const InvoiceManager: React.FC = () => {
  const [invoices, setInvoices] = useState<Invoice[]>([]);
  const [customers, setCustomers] = useState<Customer[]>([]);
  const [revenueStats, setRevenueStats] = useState<any>(null);
  const [filterStatus, setFilterStatus] = useState<string>('');
  const [searchQuery, setSearchQuery] = useState('');
  const [statusMsg, setStatusMsg] = useState<{ text: string; success: boolean } | null>(null);

  // New Invoice Modal
  const [showNewModal, setShowNewModal] = useState(false);
  const [selectedCustomerId, setSelectedCustomerId] = useState<number | ''>('');
  const [invoiceDate, setInvoiceDate] = useState(new Date().toISOString().split('T')[0]);
  const [dueDate, setDueDate] = useState(
    new Date(Date.now() + 15 * 86400000).toISOString().split('T')[0]
  );
  const [taxRate, setTaxRate] = useState<number>(18.0);
  const [discountAmount, setDiscountAmount] = useState<number>(0.0);
  const [notes, setNotes] = useState('Thank you for choosing GOKU Solutions!');
  const [items, setItems] = useState<Array<{ description: string; quantity: number; unit_price: number; discount_percent: number }>>([
    { description: 'AI Software Consulting & Implementation', quantity: 1, unit_price: 1200.0, discount_percent: 0 },
  ]);

  const showStatus = (text: string, success: boolean) => {
    setStatusMsg({ text, success });
    setTimeout(() => setStatusMsg(null), 3000);
  };

  const loadData = async () => {
    try {
      const [invList, custList, rev] = await Promise.all([
        api.getInvoices(filterStatus || undefined),
        api.getCustomers(),
        api.getRevenueSummary(),
      ]);
      setInvoices(invList);
      setCustomers(custList);
      setRevenueStats(rev);
      if (custList.length > 0 && !selectedCustomerId) {
        setSelectedCustomerId(custList[0].id);
      }
    } catch (e: any) {
      showStatus(e.message, false);
    }
  };

  useEffect(() => {
    loadData();
  }, [filterStatus]);

  // Dynamic calculations for new invoice
  const calcSubtotal = items.reduce((sum, it) => {
    const raw = (it.quantity || 0) * (it.unit_price || 0);
    const disc = raw * ((it.discount_percent || 0) / 100);
    return sum + (raw - disc);
  }, 0);
  const calcTax = Math.max(0, calcSubtotal - discountAmount) * (taxRate / 100);
  const calcGrandTotal = Math.max(0, calcSubtotal - discountAmount) + calcTax;

  const handleAddItem = () => {
    mcAudio.playPop();
    setItems([...items, { description: '', quantity: 1, unit_price: 0, discount_percent: 0 }]);
  };

  const handleRemoveItem = (idx: number) => {
    mcAudio.playClick();
    if (items.length > 1) {
      setItems(items.filter((_, i) => i !== idx));
    }
  };

  const handleItemChange = (idx: number, field: string, value: any) => {
    const updated = [...items];
    (updated[idx] as any)[field] = value;
    setItems(updated);
  };

  const handleCreateInvoice = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedCustomerId) {
      alert('Please select a customer.');
      return;
    }

    mcAudio.playClick();
    try {
      const res = await api.createInvoice({
        customer_id: Number(selectedCustomerId),
        date: invoiceDate,
        due_date: dueDate,
        tax_rate: taxRate,
        discount_amount: discountAmount,
        notes,
        items,
        status: 'Sent',
      });

      if (res.success) {
        mcAudio.playLevelUp();
        showStatus(`Trade record ${res.invoice_number} sealed with ReportLab PDF!`, true);
        setShowNewModal(false);
        loadData();
      }
    } catch (e: any) {
      showStatus(e.message, false);
    }
  };

  const filteredInvoices = invoices.filter(
    (inv) =>
      inv.invoice_number.toLowerCase().includes(searchQuery.toLowerCase()) ||
      (inv.customer_name && inv.customer_name.toLowerCase().includes(searchQuery.toLowerCase()))
  );

  return (
    <div className="p-5 space-y-5 max-w-7xl mx-auto overflow-y-auto max-h-[calc(100vh-3.5rem)] font-mono select-none">
      {/* Top Banner: Villager Trading Post Title */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3 bg-[#23252a] border-4 border-[#181a1d] p-3 shadow-md">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-[#439b28] border-2 border-t-[#77dd44] border-l-[#77dd44] border-b-[#1e4a13] border-r-[#1e4a13] flex items-center justify-center text-xl shadow">
            ❇️
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h2 className="text-sm font-black text-white uppercase tracking-wider">
                Villager Trading Post & Invoices
              </h2>
              <McBadge variant="green">REPORTLAB ENGINE</McBadge>
            </div>
            <p className="text-[10px] text-slate-400">
              Generate executive PDF invoices with exact decimal currency calculations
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

          <McButton
            variant="green"
            size="md"
            onClick={() => setShowNewModal(true)}
            icon={<Plus className="w-4 h-4" />}
          >
            NEW TRADE INVOICE
          </McButton>
        </div>
      </div>

      {/* Revenue Snapshot Cards: Stone Blocks */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="p-3.5 bg-[#292929] border-t-2 border-l-2 border-[#767e88] border-b-2 border-r-2 border-[#1e2024] shadow">
          <span className="text-[10px] text-slate-400 uppercase font-bold flex items-center justify-between">
            <span>Collected Emeralds</span>
            <span className="text-sm">❇️</span>
          </span>
          <h3 className="text-lg font-black text-[#55AA33] mt-1">
            ${revenueStats?.total_revenue?.toLocaleString() || '0.00'}
          </h3>
          <span className="text-[9px] text-slate-400 font-mono mt-0.5 block">
            {revenueStats?.paid_invoices_count || 0} Paid Trades
          </span>
        </div>

        <div className="p-3.5 bg-[#292929] border-t-2 border-l-2 border-[#767e88] border-b-2 border-r-2 border-[#1e2024] shadow">
          <span className="text-[10px] text-slate-400 uppercase font-bold flex items-center justify-between">
            <span>Pending Receivables</span>
            <Clock className="w-3.5 h-3.5 text-amber-400" />
          </span>
          <h3 className="text-lg font-black text-[#FFD700] mt-1">
            ${revenueStats?.pending_revenue?.toLocaleString() || '0.00'}
          </h3>
          <span className="text-[9px] text-amber-300 font-mono mt-0.5 block">
            {revenueStats?.unpaid_invoices_count || 0} Pending Trades
          </span>
        </div>

        <div className="p-3.5 bg-[#292929] border-t-2 border-l-2 border-[#767e88] border-b-2 border-r-2 border-[#1e2024] shadow">
          <span className="text-[10px] text-slate-400 uppercase font-bold flex items-center justify-between">
            <span>Total Issued</span>
            <Receipt className="w-3.5 h-3.5 text-[#00CFFF]" />
          </span>
          <h3 className="text-lg font-black text-white mt-1">
            {revenueStats?.total_invoices_count || 0}
          </h3>
          <span className="text-[9px] text-[#00CFFF] font-mono mt-0.5 block">Trade Records</span>
        </div>

        <div className="p-3.5 bg-[#292929] border-t-2 border-l-2 border-[#767e88] border-b-2 border-r-2 border-[#1e2024] shadow">
          <span className="text-[10px] text-slate-400 uppercase font-bold flex items-center justify-between">
            <span>PDF Renderer</span>
            <FileCheck className="w-3.5 h-3.5 text-[#a855f7]" />
          </span>
          <h3 className="text-xs font-black text-white mt-1 uppercase">ReportLab Executive</h3>
          <span className="text-[9px] text-slate-400 font-mono mt-0.5 block">Vector PDF Generation</span>
        </div>
      </div>

      {/* Revenue Chart Section: Stone Brick Panel */}
      {revenueStats?.chart_data && revenueStats.chart_data.length > 0 && (
        <McStonePanel title="Village Revenue Growth (Trading Cycle)" icon="📈">
          <div className="h-44 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={revenueStats.chart_data}>
                <CartesianGrid strokeDasharray="2 2" stroke="#3b3f46" />
                <XAxis dataKey="month" stroke="#9ca3af" fontSize={10} fontStyle="bold" />
                <YAxis stroke="#9ca3af" fontSize={10} tickFormatter={(v) => `$${v}`} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#181a1d', borderColor: '#50545c', borderRadius: '0px' }}
                  labelStyle={{ color: '#00CFFF', fontWeight: 'bold' }}
                  formatter={(value: any) => [`$${value}`, 'Revenue']}
                />
                <Bar dataKey="revenue" fill="#439b28" stroke="#77dd44" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </McStonePanel>
      )}

      {/* Invoices List with Search & Status Filters */}
      <div className="space-y-3">
        <div className="flex flex-col sm:flex-row items-center justify-between gap-3 bg-[#2b2e32] border-2 border-[#181a1d] p-2">
          <div className="w-full sm:max-w-xs flex items-center space-x-2 bg-[#181a1d] border-2 border-[#50545c] px-2.5 py-1 text-xs">
            <Search className="w-3.5 h-3.5 text-slate-400" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search by invoice # or client..."
              className="w-full bg-transparent text-white outline-none font-mono text-xs"
            />
          </div>

          <div className="flex items-center space-x-1.5 w-full sm:w-auto">
            <span className="text-[10px] text-slate-400 font-bold uppercase">FILTER:</span>
            {['', 'Sent', 'Paid', 'Draft', 'Overdue'].map((st) => (
              <McButton
                key={st}
                size="sm"
                variant={filterStatus === st ? 'green' : 'stone'}
                onClick={() => setFilterStatus(st)}
              >
                {st || 'ALL'}
              </McButton>
            ))}
          </div>
        </div>

        {filteredInvoices.length === 0 ? (
          <div className="p-10 text-center text-xs text-slate-400 italic bg-[#23252a] border-4 border-[#181a1d]">
            No invoices found. Click 'NEW TRADE INVOICE' to issue a trade record.
          </div>
        ) : (
          <div className="bg-[#292929] border-4 border-t-[#767e88] border-l-[#767e88] border-b-[#1e2024] border-r-[#1e2024] overflow-x-auto shadow">
            <table className="w-full text-left text-xs font-mono">
              <thead className="bg-[#1e2024] border-b-2 border-[#3b3f46] text-slate-400 uppercase text-[9px] font-bold">
                <tr>
                  <th className="px-4 py-2.5">INVOICE #</th>
                  <th className="px-4 py-2.5">CUSTOMER</th>
                  <th className="px-4 py-2.5">ISSUE DATE</th>
                  <th className="px-4 py-2.5">DUE DATE</th>
                  <th className="px-4 py-2.5 text-right">GRAND TOTAL</th>
                  <th className="px-4 py-2.5 text-center">STATUS</th>
                  <th className="px-4 py-2.5 text-right">PDF</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#3b3f46]">
                {filteredInvoices.map((inv) => (
                  <tr key={inv.id} className="hover:bg-[#33353b] transition">
                    <td className="px-4 py-3 font-bold text-[#00CFFF]">
                      {inv.invoice_number}
                    </td>
                    <td className="px-4 py-3 font-bold text-white">
                      {inv.customer_name || `Customer #${inv.customer_id}`}
                    </td>
                    <td className="px-4 py-3 text-slate-400">{inv.date}</td>
                    <td className="px-4 py-3 text-slate-400">{inv.due_date}</td>
                    <td className="px-4 py-3 text-right font-black text-[#55AA33]">
                      ${inv.grand_total?.toLocaleString(undefined, { minimumFractionDigits: 2 })}
                    </td>
                    <td className="px-4 py-3 text-center">
                      <McBadge
                        variant={inv.status === 'Paid' ? 'green' : inv.status === 'Sent' ? 'cyan' : 'gold'}
                      >
                        {inv.status}
                      </McBadge>
                    </td>
                    <td className="px-4 py-3 text-right">
                      <a
                        href={api.getInvoicePdfUrl(inv.id)}
                        target="_blank"
                        rel="noreferrer"
                        className="inline-flex items-center gap-1 px-2 py-1 bg-[#4a4f56] hover:bg-[#439b28] hover:text-white text-slate-200 text-[10px] font-bold border-t border-l border-[#767e88] border-b border-r border-[#2b2e32]"
                        title="Download or Print Executive PDF"
                      >
                        <Download className="w-3 h-3" />
                        <span>PDF</span>
                      </a>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Modal: Create Invoice Form */}
      {showNewModal && (
        <div className="fixed inset-0 bg-black/75 flex items-center justify-center p-4 z-50 overflow-y-auto">
          <form
            onSubmit={handleCreateInvoice}
            className="w-full max-w-2xl bg-[#5a3b1f] border-4 border-[#a87943] p-5 space-y-4 text-amber-100 shadow-2xl my-8 font-mono"
          >
            <div className="flex items-center justify-between border-b-2 border-[#382412] pb-2">
              <h3 className="text-xs font-black uppercase text-white flex items-center gap-2">
                <span>❇️ Create New Trade Invoice</span>
              </h3>
              <button
                type="button"
                onClick={() => setShowNewModal(false)}
                className="text-white hover:text-rose-400 font-black text-sm"
              >
                ✕
              </button>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs">
              <div>
                <label className="block text-amber-200 mb-1 text-[10px] font-bold uppercase">Customer *</label>
                <select
                  value={selectedCustomerId}
                  onChange={(e) => setSelectedCustomerId(Number(e.target.value))}
                  required
                  className="w-full bg-[#181a1d] border-2 border-[#50545c] px-2.5 py-1.5 text-white outline-none focus:border-[#55AA33]"
                >
                  <option value="">Select a customer...</option>
                  {customers.map((c) => (
                    <option key={c.id} value={c.id}>
                      {c.name}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-amber-200 mb-1 text-[10px] font-bold uppercase">Invoice Date</label>
                <input
                  type="date"
                  value={invoiceDate}
                  onChange={(e) => setInvoiceDate(e.target.value)}
                  className="w-full bg-[#181a1d] border-2 border-[#50545c] px-2 py-1.5 text-white outline-none focus:border-[#55AA33]"
                />
              </div>

              <div>
                <label className="block text-amber-200 mb-1 text-[10px] font-bold uppercase">Due Date</label>
                <input
                  type="date"
                  value={dueDate}
                  onChange={(e) => setDueDate(e.target.value)}
                  className="w-full bg-[#181a1d] border-2 border-[#50545c] px-2 py-1.5 text-white outline-none focus:border-[#55AA33]"
                />
              </div>
            </div>

            {/* Line Items Table */}
            <div className="space-y-2 pt-1">
              <div className="flex items-center justify-between">
                <span className="text-[10px] font-bold uppercase text-amber-200">Trade Line Items</span>
                <McButton variant="wood" size="sm" type="button" onClick={handleAddItem}>
                  + ADD ITEM
                </McButton>
              </div>

              <div className="space-y-2 max-h-48 overflow-y-auto pr-1">
                {items.map((item, idx) => (
                  <div key={idx} className="flex gap-2 items-center bg-[#452b14] p-2 border border-[#2b180a]">
                    <input
                      type="text"
                      placeholder="Item description..."
                      value={item.description}
                      onChange={(e) => handleItemChange(idx, 'description', e.target.value)}
                      required
                      className="flex-1 bg-[#181a1d] border border-[#50545c] px-2 py-1 text-white text-xs"
                    />
                    <input
                      type="number"
                      placeholder="Qty"
                      min={1}
                      value={item.quantity}
                      onChange={(e) => handleItemChange(idx, 'quantity', Number(e.target.value))}
                      className="w-16 bg-[#181a1d] border border-[#50545c] px-2 py-1 text-white text-xs"
                    />
                    <input
                      type="number"
                      placeholder="Rate ($)"
                      min={0}
                      step="any"
                      value={item.unit_price}
                      onChange={(e) => handleItemChange(idx, 'unit_price', Number(e.target.value))}
                      className="w-20 bg-[#181a1d] border border-[#50545c] px-2 py-1 text-white text-xs"
                    />
                    {items.length > 1 && (
                      <button
                        type="button"
                        onClick={() => handleRemoveItem(idx)}
                        className="p-1 bg-[#a32222] text-white hover:bg-[#bb2828]"
                      >
                        <Trash2 className="w-3.5 h-3.5" />
                      </button>
                    )}
                  </div>
                ))}
              </div>
            </div>

            {/* Summary & Totals */}
            <div className="p-3 bg-[#382412] border-2 border-[#1e1309] flex items-center justify-between text-xs">
              <div>
                <span className="text-[10px] text-amber-300 block">TAX RATE: {taxRate}% | DISC: ${discountAmount}</span>
                <span className="text-sm font-black text-[#FFD700]">GRAND TOTAL: ${calcGrandTotal.toFixed(2)}</span>
              </div>
              <div className="flex gap-2">
                <McButton variant="stone" size="sm" type="button" onClick={() => setShowNewModal(false)}>
                  CANCEL
                </McButton>
                <McButton variant="green" size="md" type="submit">
                  SEAL INVOICE
                </McButton>
              </div>
            </div>
          </form>
        </div>
      )}
    </div>
  );
};
