/**
 * Zustand global store for Halo Studio.
 * Keeps UI state that needs to persist across route transitions.
 */

import { create } from "zustand";

interface AppState {
  /** Whether the sidebar is collapsed to icon-only mode */
  sidebarCollapsed: boolean;
  toggleSidebar: () => void;

  /** Current active route path — set by layout on navigation */
  activePath: string;
  setActivePath: (path: string) => void;

  /** Global command bar visibility */
  commandBarOpen: boolean;
  openCommandBar: () => void;
  closeCommandBar: () => void;
}

export const useAppStore = create<AppState>((set) => ({
  sidebarCollapsed: false,
  toggleSidebar: () =>
    set((state) => ({ sidebarCollapsed: !state.sidebarCollapsed })),

  activePath: "/",
  setActivePath: (path) => set({ activePath: path }),

  commandBarOpen: false,
  openCommandBar: () => set({ commandBarOpen: true }),
  closeCommandBar: () => set({ commandBarOpen: false }),
}));
