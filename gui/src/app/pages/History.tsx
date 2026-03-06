import { useState } from 'react';
import { useExpenseStore, ExpenseRecord, PaymentMethod } from '../store';
import { Edit2, Trash2, Search, FileText, X, Maximize2 } from 'lucide-react';
import { toast } from 'sonner';
import { format } from 'date-fns';

export function History() {
  const { expenses, updateExpense, deleteExpense } = useExpenseStore();
  const [searchTerm, setSearchTerm] = useState('');
  
  const [editingExpense, setEditingExpense] = useState<ExpenseRecord | null>(null);
  const [previewingImage, setPreviewingImage] = useState<string | null>(null);

  const filteredExpenses = expenses.filter(exp => 
    exp.vendor.toLowerCase().includes(searchTerm.toLowerCase()) || 
    exp.payerName.toLowerCase().includes(searchTerm.toLowerCase()) ||
    exp.description.toLowerCase().includes(searchTerm.toLowerCase())
  );

  const handleDelete = (id: string, fileName: string) => {
    if (confirm(`Are you sure you want to delete ${fileName}? This will remove it from the local Dropbox.`)) {
      deleteExpense(id);
      toast.success(`Deleted ${fileName}`);
    }
  };

  const handleEditSave = (e: React.FormEvent) => {
    e.preventDefault();
    if (!editingExpense) return;

    if (editingExpense.description.length > 50) {
      toast.error('Description must be under 50 characters.');
      return;
    }

    // Reconstruct filename just in case vendor, payer, or date changed
    const ext = editingExpense.fileName.split('.').pop() || 'png';
    const cleanVendor = editingExpense.vendor.replace(/[^a-zA-Z0-9]/g, '');
    const cleanPayer = editingExpense.payerName.replace(/[^a-zA-Z0-9]/g, '');
    const newFileName = `${editingExpense.transactionDate}_${cleanVendor}_${cleanPayer}.${ext}`;

    const updated = {
      ...editingExpense,
      fileName: newFileName
    };

    updateExpense(editingExpense.id, updated);
    toast.success(`Updated entry. New file name: ${newFileName}`);
    setEditingExpense(null);
  };

  return (
    <div className="max-w-6xl mx-auto py-10 px-6">
      <header className="mb-8 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-extrabold text-slate-900">Expense History</h1>
          <p className="text-slate-500 mt-2">Manage local records saved in the Dropbox sync folder.</p>
        </div>
        
        <div className="relative">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400" />
          <input 
            type="text" 
            placeholder="Search records..." 
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="pl-9 pr-4 h-10 w-full md:w-64 border border-slate-200 rounded-lg text-sm focus:ring-indigo-500 focus:border-indigo-500 shadow-sm"
          />
        </div>
      </header>

      <div className="bg-white border border-slate-200 rounded-xl shadow-sm overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="text-xs text-slate-500 bg-slate-50 uppercase font-medium border-b border-slate-200">
              <tr>
                <th className="px-6 py-4">Receipt</th>
                <th className="px-6 py-4">Date</th>
                <th className="px-6 py-4">Payer</th>
                <th className="px-6 py-4">Vendor</th>
                <th className="px-6 py-4">Amount</th>
                <th className="px-6 py-4">Payment Method</th>
                <th className="px-6 py-4 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {filteredExpenses.length === 0 ? (
                <tr>
                  <td colSpan={7} className="px-6 py-12 text-center text-slate-500">
                    <div className="flex flex-col items-center justify-center">
                      <FileText className="w-10 h-10 mb-3 text-slate-300" />
                      <p>No records found in the local repository.</p>
                    </div>
                  </td>
                </tr>
              ) : (
                filteredExpenses.map((exp) => (
                  <tr key={exp.id} className="hover:bg-slate-50 transition-colors group">
                    <td className="px-6 py-4 whitespace-nowrap">
                      {exp.receiptImage ? (
                        <div 
                           className="relative w-12 h-12 rounded-lg border border-slate-200 overflow-hidden cursor-pointer group/thumb"
                           onClick={() => setPreviewingImage(exp.receiptImage)}
                        >
                           <img src={exp.receiptImage} alt="Receipt" className="w-full h-full object-cover" />
                           <div className="absolute inset-0 bg-slate-900/40 opacity-0 group-hover/thumb:opacity-100 transition-opacity flex items-center justify-center">
                              <Maximize2 className="w-4 h-4 text-white" />
                           </div>
                        </div>
                      ) : (
                        <div className="w-12 h-12 rounded-lg bg-slate-100 border border-slate-200 flex items-center justify-center">
                           <FileText className="w-5 h-5 text-slate-400" />
                        </div>
                      )}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      {exp.transactionDate ? format(new Date(exp.transactionDate), 'MMM d, yyyy') : 'N/A'}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap font-medium text-slate-900">
                      {exp.payerName}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      {exp.vendor}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap font-medium text-slate-900">
                      {Number(exp.amount).toLocaleString(undefined, { style: 'currency', currency: exp.currency })}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-slate-100 text-slate-800">
                        {exp.paymentMethod}
                      </span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-right space-x-2">
                      <button 
                        onClick={() => setEditingExpense(exp)}
                        className="p-1.5 text-slate-400 hover:text-indigo-600 hover:bg-indigo-50 rounded-md transition-colors"
                        title="Edit Entry"
                      >
                        <Edit2 className="w-4 h-4" />
                      </button>
                      <button 
                        onClick={() => handleDelete(exp.id, exp.fileName)}
                        className="p-1.5 text-slate-400 hover:text-red-600 hover:bg-red-50 rounded-md transition-colors"
                        title="Delete Entry"
                      >
                        <Trash2 className="w-4 h-4" />
                      </button>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Edit Modal */}
      {editingExpense && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 backdrop-blur-sm p-4 overflow-y-auto">
          <div className="bg-white rounded-2xl shadow-xl w-full max-w-2xl overflow-hidden my-8">
            <div className="flex items-center justify-between px-6 py-4 border-b border-slate-100">
              <h2 className="text-xl font-bold text-slate-800">Edit Record</h2>
              <button 
                onClick={() => setEditingExpense(null)}
                className="p-2 text-slate-400 hover:text-slate-600 hover:bg-slate-100 rounded-full transition-colors"
              >
                <X className="w-5 h-5" />
              </button>
            </div>
            
            <form onSubmit={handleEditSave} className="p-6 overflow-y-auto max-h-[calc(100vh-12rem)]">
              
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                
                <div className="space-y-4">
                  <h3 className="text-sm font-semibold text-slate-800 mb-2 border-b border-slate-100 pb-2">OCR Extracted Data</h3>
                  <div>
                    <label className="block text-xs font-medium text-slate-500 mb-1">Vendor</label>
                    <input 
                      type="text" 
                      value={editingExpense.vendor} 
                      onChange={e => setEditingExpense(prev => prev ? {...prev, vendor: e.target.value} : null)} 
                      required 
                      className="w-full text-sm border-slate-200 rounded-lg focus:ring-indigo-500 focus:border-indigo-500 h-9 px-3 border" 
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-medium text-slate-500 mb-1">Date</label>
                    <input 
                      type="date" 
                      value={editingExpense.transactionDate} 
                      onChange={e => setEditingExpense(prev => prev ? {...prev, transactionDate: e.target.value} : null)} 
                      required 
                      className="w-full text-sm border-slate-200 rounded-lg focus:ring-indigo-500 focus:border-indigo-500 h-9 px-3 border" 
                    />
                  </div>
                  <div className="flex gap-2">
                    <div className="flex-1">
                      <label className="block text-xs font-medium text-slate-500 mb-1">Amount</label>
                      <input 
                        type="number" 
                        step="0.01" 
                        value={editingExpense.amount} 
                        onChange={e => setEditingExpense(prev => prev ? {...prev, amount: parseFloat(e.target.value)} : null)} 
                        required 
                        className="w-full text-sm border-slate-200 rounded-lg focus:ring-indigo-500 focus:border-indigo-500 h-9 px-3 border" 
                      />
                    </div>
                    <div className="w-24">
                      <label className="block text-xs font-medium text-slate-500 mb-1">Currency</label>
                      <input 
                        type="text" 
                        value={editingExpense.currency} 
                        onChange={e => setEditingExpense(prev => prev ? {...prev, currency: e.target.value} : null)} 
                        required 
                        className="w-full text-sm border-slate-200 rounded-lg focus:ring-indigo-500 focus:border-indigo-500 h-9 px-3 border" 
                      />
                    </div>
                  </div>
                </div>

                <div className="space-y-4">
                  <h3 className="text-sm font-semibold text-slate-800 mb-2 border-b border-slate-100 pb-2">Manual Entry Data</h3>
                  <div>
                    <label className="block text-xs font-medium text-slate-500 mb-1">Payer Name</label>
                    <input 
                      type="text" 
                      value={editingExpense.payerName} 
                      onChange={e => setEditingExpense(prev => prev ? {...prev, payerName: e.target.value} : null)} 
                      required 
                      className="w-full text-sm border-slate-200 rounded-lg focus:ring-indigo-500 focus:border-indigo-500 h-9 px-3 border" 
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-medium text-slate-500 mb-1">
                      Description <span className="text-slate-400">({editingExpense.description.length}/50)</span>
                    </label>
                    <input 
                      type="text" 
                      maxLength={50}
                      value={editingExpense.description} 
                      onChange={e => setEditingExpense(prev => prev ? {...prev, description: e.target.value} : null)} 
                      required 
                      className="w-full text-sm border-slate-200 rounded-lg focus:ring-indigo-500 focus:border-indigo-500 h-9 px-3 border" 
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-medium text-slate-500 mb-1">Payment Method</label>
                    <select 
                      value={editingExpense.paymentMethod}
                      onChange={(e) => setEditingExpense(prev => prev ? {...prev, paymentMethod: e.target.value as PaymentMethod} : null)}
                      className="w-full text-sm border-slate-200 rounded-lg focus:ring-indigo-500 focus:border-indigo-500 h-9 px-3 border"
                    >
                      <option value="Company Credit Card">Company Credit Card</option>
                      <option value="Bank Account">Bank Account</option>
                      <option value="Personal Card">Personal Card</option>
                    </select>
                  </div>
                </div>
              </div>

              <div className="mt-6 border-t border-slate-100 pt-4">
                <h3 className="text-sm font-semibold text-slate-800 mb-2">Replace Receipt (Optional)</h3>
                <div className="flex items-center gap-4">
                  {editingExpense.receiptImage && (
                    <img src={editingExpense.receiptImage} alt="Receipt" className="w-16 h-16 object-cover rounded-lg border border-slate-200" />
                  )}
                  <input 
                    type="file" 
                    accept=".pdf, .png, .jpg, .jpeg"
                    className="text-sm text-slate-500 file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-sm file:font-semibold file:bg-indigo-50 file:text-indigo-700 hover:file:bg-indigo-100 transition-colors"
                    onChange={(e) => {
                      const file = e.target.files?.[0];
                      if (file) {
                        const newUrl = URL.createObjectURL(file);
                        setEditingExpense(prev => prev ? {...prev, receiptImage: newUrl} : null);
                        toast.success("Receipt replaced locally. Will be saved on update.");
                      }
                    }}
                  />
                </div>
              </div>

              <div className="mt-8 pt-6 border-t border-slate-100 flex justify-end gap-3">
                <button
                  type="button"
                  onClick={() => setEditingExpense(null)}
                  className="px-4 py-2 text-sm font-medium text-slate-700 bg-white border border-slate-300 rounded-lg hover:bg-slate-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-4 py-2 text-sm font-medium text-white bg-indigo-600 border border-transparent rounded-lg shadow-sm hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500"
                >
                  Save Changes
                </button>
              </div>

            </form>
          </div>
        </div>
      )}

      {/* Full Screen Image Modal for History */}
      {previewingImage && (
         <div 
            className="fixed inset-0 z-[60] flex items-center justify-center bg-slate-900/80 backdrop-blur-sm p-4" 
            onClick={() => setPreviewingImage(null)}
         >
            <div className="relative max-w-4xl max-h-screen animate-in fade-in zoom-in duration-200">
              <button 
                className="absolute -top-4 -right-4 bg-white text-slate-900 rounded-full p-2 shadow-lg hover:bg-slate-100 transition-colors" 
                onClick={() => setPreviewingImage(null)}
              >
                <X className="w-5 h-5" />
              </button>
              <img src={previewingImage} alt="Full Receipt" className="max-w-full max-h-[90vh] object-contain rounded-lg shadow-2xl" />
            </div>
         </div>
      )}
    </div>
  );
}