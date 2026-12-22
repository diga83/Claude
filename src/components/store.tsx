import { createContext, useCallback, useContext, useEffect, useMemo, useReducer, useRef, useState, type ReactNode } from 'react';
import { loadSettings, saveSettings } from '../lib/ai/settings';
import type { AISettings } from '../lib/ai/types';
import { createProject } from '../lib/project';
import { loadProject, saveProject } from '../lib/storage';
import type { Project } from '../types';

export interface Notice {
  id: number;
  text: string;
  tone: 'good' | 'stop';
  undo: boolean;
}

interface State {
  project: Project;
  past: Project[];
  /** Consecutive edits with the same key collapse into one undo step. */
  editKey: string | null;
  editAt: number;
  notice: Notice | null;
}

type Action =
  | { type: 'update'; recipe: (p: Project) => Project; key?: string; notice?: string; at: number }
  | { type: 'undo' }
  | { type: 'notify'; text: string; tone: Notice['tone'] }
  | { type: 'dismiss'; id: number };

const HISTORY_LIMIT = 100;
let noticeId = 0;

function reducer(state: State, action: Action): State {
  switch (action.type) {
    case 'update': {
      const project = action.recipe(state.project);
      if (project === state.project) return state;
      const merge = action.key && action.key === state.editKey && action.at - state.editAt < 1500;
      return {
        project,
        past: merge ? state.past : [...state.past, state.project].slice(-HISTORY_LIMIT),
        editKey: action.key ?? null,
        editAt: action.at,
        // A stale "Undo" button would revert the wrong edit, so any new edit clears it.
        notice: action.notice ? { id: ++noticeId, text: action.notice, tone: 'good', undo: true } : state.notice?.undo ? null : state.notice,
      };
    }
    case 'undo': {
      const project = state.past.at(-1);
      if (!project) return state;
      return { project, past: state.past.slice(0, -1), editKey: null, editAt: 0, notice: { id: ++noticeId, text: 'Undone', tone: 'good', undo: false } };
    }
    case 'notify':
      return { ...state, notice: { id: ++noticeId, text: action.text, tone: action.tone, undo: false } };
    case 'dismiss':
      return state.notice?.id === action.id ? { ...state, notice: null } : state;
  }
}

interface Store {
  project: Project;
  notice: Notice | null;
  canUndo: boolean;
  saved: boolean;
  settings: AISettings;
  /** `key` groups typing into one undo step; `notice` shows a toast with Undo. */
  update: (recipe: (p: Project) => Project, options?: { key?: string; notice?: string }) => void;
  undo: () => void;
  notify: (text: string, tone?: Notice['tone']) => void;
  dismiss: (id: number) => void;
  setSettings: (s: AISettings) => void;
}

const StoreContext = createContext<Store | null>(null);

export function useStore(): Store {
  const store = useContext(StoreContext);
  if (!store) throw new Error('useStore must be used inside StoreProvider');
  return store;
}

export function StoreProvider({ children }: { children: ReactNode }) {
  const [state, dispatch] = useReducer(reducer, null, (): State => ({
    project: loadProject() ?? createProject(), past: [], editKey: null, editAt: 0, notice: null,
  }));
  const [saved, setSaved] = useState(true);
  const [settings, setSettingsState] = useState(loadSettings);

  const { project } = state;
  const latest = useRef(project);
  latest.current = project;
  useEffect(() => {
    const timer = setTimeout(() => setSaved(saveProject(project)), 250);
    return () => clearTimeout(timer);
  }, [project]);
  useEffect(() => {
    const flush = () => saveProject(latest.current);
    window.addEventListener('pagehide', flush);
    return () => window.removeEventListener('pagehide', flush);
  }, []);

  const update = useCallback<Store['update']>((recipe, options) => dispatch({ type: 'update', recipe, ...options, at: Date.now() }), []);
  const undo = useCallback(() => dispatch({ type: 'undo' }), []);
  const notify = useCallback<Store['notify']>((text, tone = 'good') => dispatch({ type: 'notify', text, tone }), []);
  const dismiss = useCallback((id: number) => dispatch({ type: 'dismiss', id }), []);
  const setSettings = useCallback((s: AISettings) => {
    setSettingsState(s);
    saveSettings(s);
  }, []);

  const store = useMemo<Store>(
    () => ({ project, notice: state.notice, canUndo: state.past.length > 0, saved, settings, update, undo, notify, dismiss, setSettings }),
    [project, state.notice, state.past.length, saved, settings, update, undo, notify, dismiss, setSettings],
  );
  return <StoreContext value={store}>{children}</StoreContext>;
}
