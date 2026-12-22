import { conceptRequest, extractJson, shotRequest, type ModelRequest } from './prompts';
import type { AIProvider, EndpointSettings } from './types';

/**
 * Any endpoint that speaks the Chat Completions shape: OpenAI, OpenRouter,
 * Ollama, LM Studio, vLLM and similar.
 */
export function createOpenAIProvider(settings: EndpointSettings): AIProvider {
  const url = `${settings.baseUrl.trim().replace(/\/+$/, '').replace(/\/chat\/completions$/, '')}/chat/completions`;

  async function post(request: ModelRequest<unknown>, jsonMode: boolean, signal?: AbortSignal): Promise<Response> {
    try {
      return await fetch(url, {
        method: 'POST',
        signal,
        headers: {
          'Content-Type': 'application/json',
          // Local servers usually need no key.
          ...(settings.apiKey.trim() && { Authorization: `Bearer ${settings.apiKey.trim()}` }),
        },
        body: JSON.stringify({
          model: settings.model.trim(),
          messages: [{ role: 'system', content: request.system }, { role: 'user', content: request.user }],
          ...(jsonMode && { response_format: { type: 'json_object' } }),
        }),
      });
    } catch (error) {
      if (error instanceof DOMException && error.name === 'AbortError') throw error;
      throw new Error('Could not reach the endpoint. Check the base URL, your connection, and that it allows browser requests (CORS).');
    }
  }

  async function run<T>(request: ModelRequest<T>, signal?: AbortSignal): Promise<T> {
    let response = await post(request, true, signal);
    // Some compatible servers reject response_format; the prompt alone is enough for them.
    if (response.status === 400) response = await post(request, false, signal);
    if (!response.ok) {
      if (response.status === 401 || response.status === 403) throw new Error('The API key was rejected. Check it in Settings.');
      if (response.status === 404) throw new Error('The model or endpoint was not found. Check Settings.');
      if (response.status === 429) throw new Error('Rate limit reached. Wait a moment and try again.');
      const detail = await response.json().then((b) => b?.error?.message, () => null);
      throw new Error(`The API returned an error (${response.status})${typeof detail === 'string' ? `: ${detail}` : '.'}`);
    }
    const body = await response.json().catch(() => null);
    const choice = body?.choices?.[0];
    if (choice?.message?.refusal) throw new Error('The model declined this request. Adjust the concept or seed and try again.');
    if (choice?.finish_reason === 'length') throw new Error('The reply was cut off. Try fewer shots.');
    if (typeof choice?.message?.content !== 'string') throw new Error('The endpoint replied in an unexpected format.');
    return request.parse(extractJson(choice.message.content));
  }

  return {
    generateConcepts: (input, signal) => run(conceptRequest(input), signal),
    draftShots: (project, durations, signal) => run(shotRequest(project, durations), signal),
  };
}
