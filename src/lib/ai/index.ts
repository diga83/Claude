import { createAnthropicProvider } from './anthropic';
import { mockProvider } from './mock';
import { createOpenAIProvider } from './openai';
import type { AIProvider, AISettings, ProviderId } from './types';

/** Register new providers here. */
export const PROVIDERS: { id: ProviderId; label: string; hint: string }[] = [
  { id: 'mock', label: 'Offline', hint: 'Built-in templates. No key, no network, same input gives the same output.' },
  { id: 'anthropic', label: 'Anthropic', hint: 'The Claude API, or any endpoint that speaks the Messages format.' },
  { id: 'openai', label: 'OpenAI-compatible', hint: 'OpenAI, OpenRouter, Ollama, LM Studio and similar.' },
];

export function createProvider(settings: AISettings): AIProvider {
  switch (settings.provider) {
    case 'anthropic': return createAnthropicProvider(settings.anthropic);
    case 'openai': return createOpenAIProvider(settings.openai);
    default: return mockProvider;
  }
}

/** What still needs filling in before the provider can be used, or null. */
export function missingSetup(settings: AISettings): string | null {
  if (settings.provider === 'mock') return null;
  const s = settings[settings.provider];
  if (!URL.canParse(s.baseUrl.trim())) return 'Enter a full base URL, starting with https://';
  if (!s.model.trim()) return 'Enter a model name.';
  if (settings.provider === 'anthropic' && !s.apiKey.trim()) return 'Enter an API key.';
  return null;
}
