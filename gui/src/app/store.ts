import { create } from 'zustand';
import { persist } from 'zustand/middleware';

export type PaymentMethod = 'Company Credit Card' | 'Bank Account' | 'Personal Card';

export interface ExpenseRecord {
  id: string;
  payerName: string;
  transactionDate: string; // YYYY-MM-DD
  amount: number;
  currency: string;
  vendor: string;
  description: string; // Max 50
  paymentMethod: PaymentMethod;
  receiptImage: string; // base64 or mock path
  fileName: string; // YYYY-MM-DD_[Vendor]_[PayerName].ext
}

interface ExpenseStore {
  expenses: ExpenseRecord[];
  addExpense: (expense: ExpenseRecord) => void;
  updateExpense: (id: string, updated: Partial<ExpenseRecord>) => void;
  deleteExpense: (id: string) => void;
}

export const useExpenseStore = create<ExpenseStore>()(
  persist(
    (set) => ({
      expenses: [],
      addExpense: (expense) => set((state) => ({ expenses: [expense, ...state.expenses] })),
      updateExpense: (id, updated) =>
        set((state) => ({
          expenses: state.expenses.map((exp) => (exp.id === id ? { ...exp, ...updated } : exp)),
        })),
      deleteExpense: (id) =>
        set((state) => ({
          expenses: state.expenses.filter((exp) => exp.id !== id),
        })),
    }),
    {
      name: 'expense-storage',
    }
  )
);