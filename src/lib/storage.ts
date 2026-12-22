import { ASPECT_RATIOS, PACES, SHOT_SIZES, STRICTNESS } from '../data/options';
import type { Character, Location, Project, Shot } from '../types';
import { newId } from './id';
import { clampCount, clampTotal, MIN_SHOT, roundToStep } from './pacing';
import { createProject, createShot } from './project';

const PROJECT_KEY = 'frameforge.project.v1';
export const PROJECT_FORMAT = 'frameforge.project';

type Raw = Record<string, unknown>;
const isObject = (v: unknown): v is Raw => typeof v === 'object' && v !== null && !Array.isArray(v);
const str = (v: unknown, fallback = ''): string => (typeof v === 'string' ? v : fallback);
const oneOf = <T extends string>(v: unknown, options: { value: T }[], fallback: T): T =>
  options.find((o) => o.value === v)?.value ?? fallback;
const list = (v: unknown): Raw[] => (Array.isArray(v) ? v.filter(isObject) : []);

/**
 * Rebuilds a project field by field, so hand-edited or older files load with
 * sensible defaults and unknown keys never reach app state.
 */
export function parseProject(raw: unknown): Project {
  if (!isObject(raw)) throw new Error('This file is not a FrameForge project.');
  if (raw.format === 'frameforge.storyboard')
    throw new Error('This is a storyboard export. To reopen your work, import a project file saved with "Save project file".');
  const data = raw.format === PROJECT_FORMAT ? raw.project : raw;
  if (!isObject(data) || !Array.isArray(data.shots)) throw new Error('This file is not a FrameForge project.');

  const seen = new Set<string>();
  const id = (v: unknown): string => {
    const value = typeof v === 'string' && v && !seen.has(v) ? v : newId();
    seen.add(value);
    return value;
  };
  const characters: Character[] = list(data.characters).map((c) => ({
    id: id(c.id), name: str(c.name), anchors: str(c.anchors), wardrobe: str(c.wardrobe), lighting: str(c.lighting),
  }));
  const locations: Location[] = list(data.locations).map((l) => ({
    id: id(l.id), name: str(l.name), anchors: str(l.anchors), dressing: str(l.dressing), lighting: str(l.lighting),
  }));
  const shots: Shot[] = list(data.shots).map((s) => ({
    ...createShot(),
    id: id(s.id),
    duration: typeof s.duration === 'number' && Number.isFinite(s.duration) ? Math.max(MIN_SHOT, roundToStep(s.duration)) : 4,
    durationLocked: s.durationLocked === true,
    size: oneOf(s.size, SHOT_SIZES, 'MS'),
    movement: str(s.movement), lighting: str(s.lighting), lens: str(s.lens),
    action: str(s.action), audio: str(s.audio), avoid: str(s.avoid),
    characterIds: Array.isArray(s.characterIds) ? characters.filter((c) => (s.characterIds as unknown[]).includes(c.id)).map((c) => c.id) : [],
    locationId: locations.find((l) => l.id === s.locationId)?.id ?? null,
  }));

  const base = createProject();
  const totalDuration = typeof data.totalDuration === 'number' ? clampTotal(data.totalDuration) : base.totalDuration;
  return {
    id: str(data.id) || newId(),
    title: str(data.title), logline: str(data.logline), hook: str(data.hook), ending: str(data.ending), motif: str(data.motif),
    genre: str(data.genre, base.genre), tone: str(data.tone, base.tone), audience: str(data.audience, base.audience),
    totalDuration,
    aspectRatio: oneOf(data.aspectRatio, ASPECT_RATIOS, base.aspectRatio),
    pace: oneOf(data.pace, PACES, base.pace),
    shotCountOverride: typeof data.shotCountOverride === 'number' ? clampCount(data.shotCountOverride, totalDuration) : null,
    lockPrompts: data.lockPrompts !== false,
    strictness: oneOf(data.strictness, STRICTNESS, base.strictness),
    characters, locations, shots,
  };
}

export function importProject(json: string): Project {
  let raw: unknown;
  try {
    raw = JSON.parse(json);
  } catch {
    throw new Error('This file is not valid JSON.');
  }
  return parseProject(raw);
}

export const exportProject = (project: Project): string =>
  JSON.stringify({ format: PROJECT_FORMAT, version: 1, project }, null, 2);

export function loadProject(): Project | null {
  try {
    const saved = localStorage.getItem(PROJECT_KEY);
    return saved ? importProject(saved) : null;
  } catch {
    return null;
  }
}

/** Returns false when the browser refuses (private mode, quota). */
export function saveProject(project: Project): boolean {
  try {
    localStorage.setItem(PROJECT_KEY, exportProject(project));
    return true;
  } catch {
    return false;
  }
}
