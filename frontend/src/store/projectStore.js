import { create } from 'zustand'

export const useProjectStore = create((set, get) => ({
  projects: [],
  currentProject: null,
  messages: [],
  stlUrl: null,
  prevStlUrl: null,
  generatedCode: '',
  loading: false,
  error: null,

  // Theme
  theme: 'dark',

  // Viewport
  viewportMode: 'single',

  // Measure
  measureMode: false,
  measurePoints: [],

  setProjects: (projects) => set({ projects }),
  setCurrentProject: (project) => set({ currentProject: project }),
  setMessages: (messages) => set({ messages }),
  addMessage: (message) => set((s) => ({ messages: [...s.messages, message] })),
  setStlUrl: (url) => set((s) => ({ prevStlUrl: s.stlUrl, stlUrl: url })),
  setGeneratedCode: (code) => set({ generatedCode: code }),
  setLoading: (loading) => set({ loading }),
  setError: (error) => set({ error }),

  toggleTheme: () => set((s) => ({ theme: s.theme === 'dark' ? 'light' : 'dark' })),
  setViewportMode: (mode) => set({ viewportMode: mode }),
  toggleMeasure: () => set((s) => ({ measureMode: !s.measureMode, measurePoints: [] })),
  setMeasurePoints: (pts) => set({ measurePoints: pts }),
  clearMeasure: () => set({ measurePoints: [] }),
}))
