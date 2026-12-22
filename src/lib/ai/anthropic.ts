import { conceptRequest, extractJson, shotRequest, type ModelRequest } from './prompts';
import type { AIProvider, EndpointSettings } from './types';

const OFFICIAL_HOST = 'api.anthropic.com';

/** Models that accept server-side refusal fallbacks on the first-party API. */
const FALLBACK_MODELS = new Set([
  'claude-fable-5-2', 'claude-fable-5-1', 'claude-opus-5-6', 'claude-opus-5-5', 'claude-opus-5', 'claude-sonnet-5-6', 'claude-sonnet-5-5',
]);

export function createAnthropicProvider(settings: EndpointSettings): AIProvider {
  const baseURL = settings.baseUrl.trim().replace(/\/+$/, '').replace(/\/v1$/, '');

  async function run<T>(request: ModelRequest<T>, signal?: AbortSignal): Promise<T> {
    const official = URL.parse(baseURL)?.hostname === OFFICIAL_HOST;
    // Loaded on demand so offline mode never downloads the SDK.
    const { default: Anthropic } = await import('@anthropic-ai/sdk');
    const client = new Anthropic({
      apiKey: settings.apiKey.trim(),
      baseURL,
      // The SDK sends a bearer token; many compatible gateways read X-Api-Key instead.
      ...(!official && { defaultHeaders: { 'X-Api-Key': settings.apiKey.trim() } }),
      // The key belongs to the person using this browser. For a shared
      // deployment, proxy through your own server instead (see README).
      dangerouslyAllowBrowser: true,
    });
    const model = settings.model.trim();
    const base = { model, max_tokens: 16000, system: request.system, messages: [{ role: 'user' as const, content: request.user }] };

    try {
      // Compatible gateways often reject newer fields, so they get the plain request.
      const response = official
        ? await client.beta.messages.create(
            {
              ...base,
              output_config: { format: { type: 'json_schema', schema: request.schema } },
              ...(FALLBACK_MODELS.has(model) && { betas: ['server-side-fallback-2026-07-01'], fallbacks: 'default' as const }),
            },
            { signal },
          )
        : await client.messages.create(base, { signal });

      if (response.stop_reason === 'refusal') throw new Error('The model declined this request. Adjust the concept or seed and try again.');
      if (response.stop_reason === 'max_tokens') throw new Error('The reply was cut off. Try fewer shots.');
      if (response.stop_reason !== 'end_turn') throw new Error('The model stopped before finishing. Try again.');
      const reply = response.content.map((b) => (b.type === 'text' ? b.text : '')).join('');
      return request.parse(extractJson(reply));
    } catch (error) {
      if (error instanceof Anthropic.APIUserAbortError) throw new DOMException('Cancelled', 'AbortError');
      if (error instanceof Anthropic.AuthenticationError) throw new Error('The API key was rejected. Check it in Settings.');
      if (error instanceof Anthropic.NotFoundError) throw new Error(`Model "${model}" or the endpoint was not found. Check Settings.`);
      if (error instanceof Anthropic.RateLimitError) throw new Error('Rate limit reached. Wait a moment and try again.');
      if (error instanceof Anthropic.APIConnectionError)
        throw new Error('Could not reach the endpoint. Check the base URL, your connection, and that it allows browser requests (CORS).');
      if (error instanceof Anthropic.APIError) throw new Error(`The API returned an error (${error.status ?? 'unknown'}): ${error.message}`);
      throw error;
    }
  }

  return {
    generateConcepts: (input, signal) => run(conceptRequest(input), signal),
    draftShots: (project, durations, signal) => run(shotRequest(project, durations), signal),
  };
}
