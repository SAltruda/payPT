import { useState, useRef } from 'react';
import { UploadCloud, CheckCircle2, FileText, Loader2, X, Maximize2 } from 'lucide-react';
import { toast } from 'sonner';
import { useExpenseStore, PaymentMethod } from '../store';
import { useNavigate } from 'react-router';

const MOCK_VENDORS = ['Stripe', 'AWS', 'Delta Airlines', 'Uber', 'WeWork', 'Starbucks', 'Adobe', 'Home Depot'];

const generateMockOCR = () => ({
  vendor: MOCK_VENDORS[Math.floor(Math.random() * MOCK_VENDORS.length)],
  amount: (Math.random() * 500 + 10).toFixed(2),
  transactionDate: new Date(Date.now() - Math.random() * 10000000000).toISOString().split('T')[0],
  currency: 'USD'
});

export function Dashboard() {
  const [file, setFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [isOcrLoading, setIsOcrLoading] = useState(false);
  
  const [isFullScreenPreview, setIsFullScreenPreview] = useState(false);
  
  const [payerName, setPayerName] = useState('');
  const [description, setDescription] = useState('');
  const [paymentMethod, setPaymentMethod] = useState<PaymentMethod>('Company Credit Card');
  
  const [transactionDate, setTransactionDate] = useState('');
  const [amount, setAmount] = useState('');
  const [currency, setCurrency] = useState('');
  const [vendor, setVendor] = useState('');

  const fileInputRef = useRef<HTMLInputElement>(null);
  const addExpense = useExpenseStore(state => state.addExpense);
  const navigate = useNavigate();

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = e.target.files?.[0];
    if (selectedFile) {
      processFile(selectedFile);
    }
  };

  const processFile = (file: File) => {
    setFile(file);
    const objectUrl = URL.createObjectURL(file);
    setPreviewUrl(objectUrl);
    
    // Simulate OCR Process
    setIsOcrLoading(true);
    setTimeout(() => {
      const ocrData = generateMockOCR();
      setTransactionDate(ocrData.transactionDate);
      setAmount(ocrData.amount);
      setCurrency(ocrData.currency);
      setVendor(ocrData.vendor);
      setIsOcrLoading(false);
      toast.success("Local OCR complete");
    }, 1500);
  };

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    const droppedFile = e.dataTransfer.files?.[0];
    if (droppedFile) {
      processFile(droppedFile);
    }
  };

  const removeFile = () => {
    setFile(null);
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    setPreviewUrl(null);
    setTransactionDate('');
    setAmount('');
    setCurrency('');
    setVendor('');
    setPayerName('');
    setDescription('');
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) {
      toast.error('Please attach a receipt image.');
      return;
    }
    if (description.length > 50) {
      toast.error('Description must be under 50 characters.');
      return;
    }

    const ext = file.name.split('.').pop() || 'png';
    const cleanVendor = vendor.replace(/[^a-zA-Z0-9]/g, '');
    const cleanPayer = payerName.replace(/[^a-zA-Z0-9]/g, '');
    const fileName = `${transactionDate}_${cleanVendor}_${cleanPayer}.${ext}`;

    const newExpense = {
      id: crypto.randomUUID(),
      payerName,
      transactionDate,
      amount: parseFloat(amount),
      currency,
      vendor,
      description,
      paymentMethod,
      receiptImage: previewUrl || '',
      fileName
    };

    addExpense(newExpense);
    toast.success(`Saved and synced to Dropbox folder: receipts/${fileName}`);
    navigate('/history');
  };

  return (
    <div className="max-w-4xl mx-auto py-10 px-6">
      <header className="mb-8">
        <h1 className="text-3xl font-extrabold text-slate-900">Upload Receipt</h1>
        <p className="text-slate-500 mt-2">Extract details via local OCR and sync automatically.</p>
      </header>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        
        {/* Left Column: Upload & OCR */}
        <div className="space-y-6">
          {!file ? (
            <div 
              onDragOver={handleDragOver}
              onDrop={handleDrop}
              onClick={() => fileInputRef.current?.click()}
              className="border-2 border-dashed border-indigo-200 rounded-xl bg-indigo-50/50 hover:bg-indigo-50 flex flex-col items-center justify-center p-12 text-center cursor-pointer transition-colors"
            >
              <UploadCloud className="w-12 h-12 text-indigo-500 mb-4" />
              <p className="text-sm font-medium text-slate-700">Drag & drop your receipt</p>
              <p className="text-xs text-slate-500 mt-1">PDF, JPG, PNG allowed</p>
              <input 
                type="file" 
                ref={fileInputRef} 
                onChange={handleFileChange}
                accept=".pdf, .png, .jpg, .jpeg"
                className="hidden" 
              />
            </div>
          ) : (
            <div className="border border-slate-200 rounded-xl overflow-hidden bg-white shadow-sm relative group">
               <button 
                  onClick={removeFile}
                  className="absolute top-2 right-2 bg-slate-900/50 hover:bg-slate-900 text-white p-1.5 rounded-full z-10 transition-colors"
                >
                  <X className="w-4 h-4" />
                </button>
              
              <div className="aspect-[4/3] bg-slate-100 relative flex items-center justify-center overflow-hidden group/preview">
                {previewUrl ? (
                   <>
                     <img src={previewUrl} alt="Receipt Preview" className="object-cover w-full h-full" />
                     <button 
                        type="button"
                        onClick={(e) => { e.preventDefault(); e.stopPropagation(); setIsFullScreenPreview(true); }}
                        className="absolute bottom-2 right-2 bg-slate-900/60 hover:bg-slate-900 text-white p-2 rounded-lg opacity-0 group-hover/preview:opacity-100 transition-opacity z-10 flex items-center gap-2"
                        title="View Full Size"
                     >
                        <Maximize2 className="w-4 h-4" />
                        <span className="text-xs font-medium">Enlarge</span>
                     </button>
                   </>
                ) : (
                  <FileText className="w-12 h-12 text-slate-300" />
                )}
                
                {isOcrLoading && (
                  <div className="absolute inset-0 bg-slate-900/60 backdrop-blur-sm flex flex-col items-center justify-center text-white z-10">
                     <Loader2 className="w-8 h-8 animate-spin mb-3" />
                     <p className="font-medium text-sm">Processing local OCR...</p>
                  </div>
                )}
              </div>
              <div className="p-4 bg-white border-t border-slate-100 flex items-center">
                <CheckCircle2 className="w-5 h-5 text-emerald-500 mr-2 flex-shrink-0" />
                <span className="text-sm text-slate-700 truncate font-medium">{file.name}</span>
              </div>
            </div>
          )}

          {/* Full Screen Image Modal */}
          {isFullScreenPreview && previewUrl && (
             <div 
                className="fixed inset-0 z-[60] flex items-center justify-center bg-slate-900/80 backdrop-blur-sm p-4" 
                onClick={() => setIsFullScreenPreview(false)}
             >
                <div className="relative max-w-4xl max-h-screen animate-in fade-in zoom-in duration-200">
                  <button 
                    className="absolute -top-4 -right-4 bg-white text-slate-900 rounded-full p-2 shadow-lg hover:bg-slate-100 transition-colors" 
                    onClick={() => setIsFullScreenPreview(false)}
                  >
                    <X className="w-5 h-5" />
                  </button>
                  <img src={previewUrl} alt="Full Receipt" className="max-w-full max-h-[90vh] object-contain rounded-lg shadow-2xl" />
                </div>
             </div>
          )}

          {/* OCR Extracted Data Visualizer */}
          <div className="bg-slate-50 border border-slate-200 rounded-xl p-5">
            <h3 className="text-sm font-semibold text-slate-800 mb-4 flex items-center">
              <span className="w-2 h-2 rounded-full bg-indigo-500 mr-2"></span>
              Extracted Details (Editable)
            </h3>
            
            <div className="grid grid-cols-2 gap-4">
               <div>
                  <label className="block text-xs font-medium text-slate-500 mb-1">Vendor</label>
                  <input type="text" value={vendor} onChange={e => setVendor(e.target.value)} required placeholder="Vendor" className="w-full text-sm border-slate-200 rounded-lg focus:ring-indigo-500 focus:border-indigo-500 h-9 px-3 border shadow-sm" />
               </div>
               <div>
                  <label className="block text-xs font-medium text-slate-500 mb-1">Date</label>
                  <input type="date" value={transactionDate} onChange={e => setTransactionDate(e.target.value)} required className="w-full text-sm border-slate-200 rounded-lg focus:ring-indigo-500 focus:border-indigo-500 h-9 px-3 border shadow-sm" />
               </div>
               <div>
                  <label className="block text-xs font-medium text-slate-500 mb-1">Amount</label>
                  <input type="number" step="0.01" value={amount} onChange={e => setAmount(e.target.value)} required placeholder="0.00" className="w-full text-sm border-slate-200 rounded-lg focus:ring-indigo-500 focus:border-indigo-500 h-9 px-3 border shadow-sm" />
               </div>
               <div>
                  <label className="block text-xs font-medium text-slate-500 mb-1">Currency</label>
                  <input type="text" value={currency} onChange={e => setCurrency(e.target.value)} required placeholder="USD" className="w-full text-sm border-slate-200 rounded-lg focus:ring-indigo-500 focus:border-indigo-500 h-9 px-3 border shadow-sm" />
               </div>
            </div>
          </div>
        </div>

        {/* Right Column: User Input Form */}
        <div>
          <form onSubmit={handleSubmit} className="bg-white border border-slate-200 rounded-xl p-6 shadow-sm">
            <h2 className="text-lg font-bold text-slate-800 mb-6">Expense Details</h2>
            
            <div className="space-y-5">
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1.5">
                  Payer Name
                </label>
                <input 
                  type="text" 
                  required
                  value={payerName}
                  onChange={(e) => setPayerName(e.target.value)}
                  placeholder="e.g. Jane Doe"
                  className="w-full text-sm border-slate-200 rounded-lg focus:ring-indigo-500 focus:border-indigo-500 h-10 px-3 border shadow-sm"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1.5">
                  Description
                  <span className="text-xs text-slate-400 ml-2 font-normal">
                    {description.length}/50 chars
                  </span>
                </label>
                <input 
                  type="text" 
                  required
                  maxLength={50}
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  placeholder="Business dinner"
                  className="w-full text-sm border-slate-200 rounded-lg focus:ring-indigo-500 focus:border-indigo-500 h-10 px-3 border shadow-sm"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1.5">
                  Payment Method
                </label>
                <select 
                  value={paymentMethod}
                  onChange={(e) => setPaymentMethod(e.target.value as PaymentMethod)}
                  className="w-full text-sm border-slate-200 rounded-lg focus:ring-indigo-500 focus:border-indigo-500 h-10 px-3 border shadow-sm"
                >
                  <option value="Company Credit Card">Company Credit Card</option>
                  <option value="Bank Account">Bank Account</option>
                  <option value="Personal Card">Personal Card</option>
                </select>
              </div>

            </div>

            <div className="mt-8 pt-6 border-t border-slate-100">
              <button
                type="submit"
                disabled={!file || isOcrLoading}
                className="w-full flex justify-center items-center h-10 px-4 border border-transparent rounded-lg shadow-sm text-sm font-medium text-white bg-indigo-600 hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
              >
                Commit to Local File System
              </button>
            </div>
          </form>
        </div>

      </div>
    </div>
  );
}