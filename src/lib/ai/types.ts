import type { Concept, IdeaInput, Project, ShotDraft } from '../../types';

/**
 * The seam between the app and any model. To add a provider, implement this
 * interface and register it in ./index.ts. Nothing else needs to change.
 */
export interface AIProvider {
  generateConcepts(input: IdeaInput, signal?: AbortSignal): Promise<Concept[]>;
  /** Drafts exactly one entry per shot in `durations`. */
  draftShots(project: Project, durations: number[], signal?: AbortSignal): Promise<ShotDraft[]>;
}

export type ProviderId = 'mock' | 'anthropic' | 'openai';

export interface AISettings {
  provider: ProviderId;
  anthropic: EndpointSettings;
  openai: EndpointSettings;
  /** false keeps keys in sessionStorage, so they go when the tab closes. */
  rememberKeys: boolean;
}

export interface EndpointSettings {
  baseUrl: string;
  model: string;
  apiKey: string;
}
