import { useState } from 'react';
import { missingSetup, PROVIDERS } from '../lib/ai';
import type { AISettings, EndpointSettings } from '../lib/ai/types';
import { useStore } from './store';
import { Button, Dialog, ErrorNote, Field, Segmented, TextField } from './ui';

export function SettingsDialog({ onClose }: { onClose: () => void }) {
  const { settings, setSettings, notify } = useStore();
  const [draft, setDraft] = useState<AISettings>(settings);
  const [error, setError] = useState<string | null>(null);
  const [showKey, setShowKey] = useState(false);
  const id = draft.provider;
  const endpoint = id === 'mock' ? null : draft[id];
  const set = (patch: Partial<EndpointSettings>) => id !== 'mock' && setDraft({ ...draft, [id]: { ...draft[id], ...patch } });

  const save = () => {
    const missing = missingSetup(draft);
    if (missing) return setError(missing);
    setSettings(draft);
    notify('Settings saved');
    onClose();
  };

  return (
    <Dialog title="AI settings" onClose={onClose}>
      <form className="flex flex-col gap-4 p-5" onSubmit={(e) => { e.preventDefault(); save(); }}>
        <Segmented label="Writes concepts and shot drafts" value={id} onChange={(provider) => { setError(null); setDraft({ ...draft, provider }); }} options={PROVIDERS.map((p) => ({ value: p.id, label: p.label }))} />
        <p className="text-sm text-soft">{PROVIDERS.find((p) => p.id === id)?.hint}</p>
        {endpoint && (
          <>
            <TextField label="Base URL" value={endpoint.baseUrl} onChange={(baseUrl) => set({ baseUrl })} />
            <TextField label="Model" value={endpoint.model} onChange={(model) => set({ model })} hint="The exact model ID your provider lists." />
            <Field label={id === 'openai' ? 'API key (leave empty for local servers)' : 'API key'}>
              {(fieldId) => (
                <div className="flex gap-2">
                  <input id={fieldId} type={showKey ? 'text' : 'password'} autoComplete="off" spellCheck={false} className="control" value={endpoint.apiKey} onChange={(e) => set({ apiKey: e.target.value })} />
                  <Button onClick={() => setShowKey(!showKey)}>{showKey ? 'Hide' : 'Show'}</Button>
                </div>
              )}
            </Field>
            <label className="flex items-start gap-2.5 text-sm">
              <input type="checkbox" className="mt-1 accent-key" checked={draft.rememberKeys} onChange={(e) => setDraft({ ...draft, rememberKeys: e.target.checked })} />
              <span>Remember keys on this device<span className="block text-faint">Otherwise they are forgotten when this tab closes. Keys go only to the base URL above, straight from your browser, and never into project files.</span></span>
            </label>
          </>
        )}
        {error && <ErrorNote>{error}</ErrorNote>}
        <div className="flex justify-end gap-2"><Button look="quiet" onClick={onClose}>Cancel</Button><Button look="primary" type="submit">Save settings</Button></div>
      </form>
    </Dialog>
  );
}
