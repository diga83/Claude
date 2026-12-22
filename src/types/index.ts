export type AspectRatio = '16:9' | '9:16' | '2.39:1';
export type ShotSize = 'ECU' | 'CU' | 'MCU' | 'MS' | 'WS' | 'EWS';
export type Pace = 'slow' | 'measured' | 'fast';
export type Strictness = 'standard' | 'broadcast';

export interface Character {
  id: string;
  name: string;
  /** Visual anchors: the physical details that must not drift between shots. */
  anchors: string;
  wardrobe: string;
  lighting: string;
}

export interface Location {
  id: string;
  name: string;
  anchors: string;
  /** The location equivalent of wardrobe: props, set dressing, surfaces. */
  dressing: string;
  lighting: string;
}

export interface Shot {
  id: string;
  /** Seconds, in 0.5s steps. */
  duration: number;
  /** Locked durations are left alone when the timeline is rebalanced. */
  durationLocked: boolean;
  size: ShotSize;
  movement: string;
  lighting: string;
  lens: string;
  action: string;
  audio: string;
  avoid: string;
  characterIds: string[];
  locationId: string | null;
}

export interface Project {
  id: string;
  title: string;
  logline: string;
  hook: string;
  ending: string;
  /** The prop or image the story turns on. */
  motif: string;
  genre: string;
  tone: string;
  audience: string;
  totalDuration: number;
  aspectRatio: AspectRatio;
  pace: Pace;
  /** null means "use the recommended count". */
  shotCountOverride: number | null;
  lockPrompts: boolean;
  strictness: Strictness;
  characters: Character[];
  locations: Location[];
  shots: Shot[];
}

export interface IdeaInput {
  genre: string;
  tone: string;
  audience: string;
  seed: string;
  count: number;
  /** Bumped by "Regenerate" so offline mode returns a new, repeatable batch. */
  variation: number;
}

export interface Concept {
  title: string;
  logline: string;
  hook: string;
  ending: string;
  motif: string;
  /** A directing note for the chosen audience, shown on the concept card. */
  note?: string;
  /** Starter Bible cards, used only when the project Bible is still empty. */
  lead?: Omit<Character, 'id'>;
  place?: Omit<Location, 'id'>;
}

/** A shot as drafted by a provider, before ids and durations are attached. */
export interface ShotDraft {
  size: ShotSize;
  movement: string;
  lighting: string;
  lens: string;
  action: string;
  audio: string;
  avoid: string;
  /** Names of Bible cards, resolved to ids by the app. */
  characters: string[];
  location: string;
}
