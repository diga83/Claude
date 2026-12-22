import type { AISettings, EndpointSettings, ProviderId } from './types';

const SETTINGS_KEY = 'frameforge.settings.v1';
const KEYS_KEY = 'frameforge.keys.v1';

export const DEFAULT_SETTINGS: AISettings = {
  provider: 'mock',
  anthropic: { baseUrl: 'https://api.anthropic.com', model: 'claude-opus-5-6', apiKey: '' },
  openai: { baseUrl: 'https://api.openai.com/v1', model: '', apiKey: '' },
  rememberKeys: false,
};

const read = (store: Storage, key: string): Record<string, any> => {
  try {
    const value: unknown = JSON.parse(store.getItem(key) ?? '{}');
    return typeof value === 'object' && value ? value : {};
  } catch {
    return {};
  }
};

export function loadSettings(): AISettings {
  try {
    const saved = read(localStorage, SETTINGS_KEY);
    const keys = { ...read(localStorage, KEYS_KEY), ...read(sessionStorage, KEYS_KEY) };
    const endpoint = (id: 'anthropic' | 'openai'): EndpointSettings => ({
      baseUrl: String(saved[id]?.baseUrl ?? DEFAULT_SETTINGS[id].baseUrl),
      model: String(saved[id]?.model ?? DEFAULT_SETTINGS[id].model),
      apiKey: String(keys[id] ?? ''),
    });
    const provider: ProviderId = ['anthropic', 'openai'].includes(saved.provider) ? saved.provider : 'mock';
    return { provider, anthropic: endpoint('anthropic'), openai: endpoint('openai'), rememberKeys: saved.rememberKeys === true };
  } catch {
    return DEFAULT_SETTINGS;
  }
}

/** Keys live apart from the project, so they can never end up in an export. */
export function saveSettings(s: AISettings): void {
  try {
    const { apiKey: _a, ...anthropic } = s.anthropic;
    const { apiKey: _o, ...openai } = s.openai;
    localStorage.setItem(SETTINGS_KEY, JSON.stringify({ provider: s.provider, rememberKeys: s.rememberKeys, anthropic, openai }));
    const [use, clear] = s.rememberKeys ? [localStorage, sessionStorage] : [sessionStorage, localStorage];
    clear.removeItem(KEYS_KEY);
    use.setItem(KEYS_KEY, JSON.stringify({ anthropic: s.anthropic.apiKey, openai: s.openai.apiKey }));
  } catch {
    // Storage is unavailable; settings still apply until the tab closes.
  }
}
