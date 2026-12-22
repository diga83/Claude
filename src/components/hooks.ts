import { useCallback, useEffect, useRef, useState } from 'react';
import { createProvider, missingSetup } from '../lib/ai';
import type { AIProvider } from '../lib/ai/types';
import { useStore } from './store';

export const VIEWS = ['ideas', 'pacing', 'bible', 'storyboard', 'safety'] as const;
export type View = (typeof VIEWS)[number];

const fromHash = (): View => VIEWS.find((v) => `#${v}` === window.location.hash) ?? 'ideas';

export function useView(): [View, (v: View) => void] {
  const [view, setView] = useState(fromHash);
  useEffect(() => {
    const sync = () => {
      setView(fromHash());
      window.scrollTo(0, 0);
    };
    window.addEventListener('hashchange', sync);
    return () => window.removeEventListener('hashchange', sync);
  }, []);
  return [view, useCallback((v: View) => void (window.location.hash = v), [])];
}

/** Runs one provider call at a time, with busy, error and cancel handling. */
export function useGenerator() {
  const { settings } = useStore();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const controller = useRef<AbortController | null>(null);
  useEffect(() => () => controller.current?.abort(), []);

  const run = async <T,>(task: (provider: AIProvider, signal: AbortSignal) => Promise<T>, onDone: (result: T) => void) => {
    const missing = missingSetup(settings);
    if (missing) return setError(`${missing} You will find this in AI settings.`);
    controller.current?.abort();
    const current = new AbortController();
    controller.current = current;
    setBusy(true);
    setError(null);
    try {
      const result = await task(createProvider(settings), current.signal);
      if (!current.signal.aborted) onDone(result);
    } catch (e) {
      if (!current.signal.aborted) setError(e instanceof Error ? e.message : 'Something went wrong. Try again.');
    } finally {
      if (controller.current === current) setBusy(false);
    }
  };
  const cancel = () => controller.current?.abort();
  return { busy, error, run, cancel };
}

export function useCopy() {
  const { notify } = useStore();
  return async (text: string, message: string) => {
    try {
      await navigator.clipboard.writeText(text);
      notify(message);
    } catch {
      // Clipboard API is blocked on plain http and in some embeds.
      const area = document.createElement('textarea');
      area.value = text;
      area.style.position = 'fixed';
      area.style.opacity = '0';
      (document.querySelector('dialog[open]') ?? document.body).append(area);
      area.select();
      const ok = document.execCommand('copy');
      area.remove();
      notify(ok ? message : 'Your browser blocked copying. Select the text and copy it by hand.', ok ? 'good' : 'stop');
    }
  };
}

export function download(name: string, content: string, type: string): void {
  const url = URL.createObjectURL(new Blob([content], { type }));
  const a = Object.assign(document.createElement('a'), { href: url, download: name });
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
