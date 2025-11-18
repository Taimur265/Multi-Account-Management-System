import { create } from 'zustand';
import type { Account } from '../types';

interface AccountState {
  accounts: Account[];
  selectedAccountId: number | null;
  setAccounts: (accounts: Account[]) => void;
  selectAccount: (id: number | null) => void;
  addAccount: (account: Account) => void;
  updateAccount: (id: number, account: Partial<Account>) => void;
  removeAccount: (id: number) => void;
}

export const useAccountStore = create<AccountState>((set) => ({
  accounts: [],
  selectedAccountId: null,
  setAccounts: (accounts) => set({ accounts }),
  selectAccount: (id) => set({ selectedAccountId: id }),
  addAccount: (account) => set((state) => ({ accounts: [...state.accounts, account] })),
  updateAccount: (id, updates) => set((state) => ({
    accounts: state.accounts.map((acc) =>
      acc.id === id ? { ...acc, ...updates } : acc
    ),
  })),
  removeAccount: (id) => set((state) => ({
    accounts: state.accounts.filter((acc) => acc.id !== id),
    selectedAccountId: state.selectedAccountId === id ? null : state.selectedAccountId,
  })),
}));
