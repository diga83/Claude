import { MOVEMENTS } from '../data/options';
import type { Character, Concept, Location, Project, Shot, ShotDraft } from '../types';
import { newId } from './id';

export const createShot = (patch: Partial<Shot> = {}): Shot => ({
  id: newId(), duration: 4, durationLocked: false, size: 'MS', movement: MOVEMENTS[0], lighting: '', lens: '',
  action: '', audio: '', avoid: '', characterIds: [], locationId: null, ...patch,
});
export const createCharacter = (patch: Partial<Character> = {}): Character => ({
  id: newId(), name: '', anchors: '', wardrobe: '', lighting: '', ...patch,
});
export const createLocation = (patch: Partial<Location> = {}): Location => ({
  id: newId(), name: '', anchors: '', dressing: '', lighting: '', ...patch,
});
export const createProject = (patch: Partial<Project> = {}): Project => ({
  id: newId(), title: '', logline: '', hook: '', ending: '', motif: '', genre: 'Thriller', tone: 'Tense', audience: 'General audience',
  totalDuration: 30, aspectRatio: '16:9', pace: 'measured', shotCountOverride: null, lockPrompts: true, strictness: 'standard',
  characters: [], locations: [], shots: [], ...patch,
});

/** Promoting a concept sets the story. It only seeds the Bible when it is empty. */
export function promoteConcept(project: Project, concept: Concept, meta: Pick<Project, 'genre' | 'tone' | 'audience'>): Project {
  const bibleEmpty = !project.characters.length && !project.locations.length;
  const { title, logline, hook, ending, motif } = concept;
  return {
    ...project, ...meta, title, logline, hook, ending, motif,
    characters: bibleEmpty && concept.lead ? [createCharacter(concept.lead)] : project.characters,
    locations: bibleEmpty && concept.place ? [createLocation(concept.place)] : project.locations,
  };
}

export const isBlank = (shot: Shot): boolean => !shot.action.trim();

/** Fills blank shots from a draft. Shots that already have an action are untouched. */
export function applyDrafts(project: Project, shots: Shot[], drafts: ShotDraft[]): Shot[] {
  const find = <T extends { id: string; name: string }>(items: T[], name: string) =>
    items.find((x) => x.name.trim().toLowerCase() === name.trim().toLowerCase())?.id;
  return shots.map((shot, i) => {
    const d = drafts[i];
    if (!d || !isBlank(shot)) return shot;
    return {
      ...shot,
      size: d.size, movement: d.movement, lighting: d.lighting, lens: d.lens, action: d.action, audio: d.audio, avoid: d.avoid,
      characterIds: d.characters.flatMap((n) => find(project.characters, n) ?? []),
      locationId: find(project.locations, d.location) ?? null,
    };
  });
}

/** Removes a Bible card and every reference to it. */
export const removeCharacter = (p: Project, id: string): Project => ({
  ...p,
  characters: p.characters.filter((c) => c.id !== id),
  shots: p.shots.map((s) => (s.characterIds.includes(id) ? { ...s, characterIds: s.characterIds.filter((x) => x !== id) } : s)),
});
export const removeLocation = (p: Project, id: string): Project => ({
  ...p,
  locations: p.locations.filter((l) => l.id !== id),
  shots: p.shots.map((s) => (s.locationId === id ? { ...s, locationId: null } : s)),
});

export function moveItem<T>(items: T[], from: number, to: number): T[] {
  if (from === to || from < 0 || to < 0 || from >= items.length || to >= items.length) return items;
  const next = [...items];
  next.splice(to, 0, ...next.splice(from, 1));
  return next;
}
