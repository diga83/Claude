import type { Project, Shot } from '../types';
import { mentionsMinor, sanitizeText, type SanitizeResult, worstSeverity } from './sanitizer';

export const SHOT_FIELDS = [
  { key: 'action', label: 'Action' }, { key: 'movement', label: 'Camera' }, { key: 'lighting', label: 'Lighting' },
  { key: 'lens', label: 'Lens' }, { key: 'audio', label: 'Audio' }, { key: 'avoid', label: 'Avoid' },
] as const;
const CHARACTER_FIELDS = [
  { key: 'name', label: 'Name' }, { key: 'anchors', label: 'Anchors' }, { key: 'wardrobe', label: 'Wardrobe' }, { key: 'lighting', label: 'Lighting' },
] as const;
const LOCATION_FIELDS = [
  { key: 'name', label: 'Name' }, { key: 'anchors', label: 'Anchors' }, { key: 'dressing', label: 'Set dressing' }, { key: 'lighting', label: 'Lighting' },
] as const;

export interface FieldReview {
  key: string;
  label: string;
  text: string;
  result: SanitizeResult;
}
export interface ItemReview {
  kind: 'shot' | 'character' | 'location';
  id: string;
  title: string;
  fields: FieldReview[];
}

type Field = { key: string; label: string };

function reviewFields(item: object, fields: readonly Field[], project: Project, minorPresent: boolean): FieldReview[] {
  return fields.flatMap(({ key, label }) => {
    const text = String((item as Record<string, unknown>)[key] ?? '');
    const result = sanitizeText(text, { strictness: project.strictness, minorPresent, isAvoidList: key === 'avoid' });
    return result.findings.length ? [{ key, label, text, result }] : [];
  });
}

const join = (item: object, fields: readonly Field[]) =>
  fields.filter((f) => f.key !== 'avoid').map((f) => (item as Record<string, unknown>)[f.key]).join('. ');

/**
 * Whether a minor appears anywhere in what this shot sends to a model: its own
 * fields plus the linked Bible cards.
 */
function shotHasMinor(shot: Shot, project: Project): boolean {
  const cast = project.characters.filter((c) => shot.characterIds.includes(c.id));
  const place = project.locations.filter((l) => l.id === shot.locationId);
  return mentionsMinor(
    [join(shot, SHOT_FIELDS), ...cast.map((c) => join(c, CHARACTER_FIELDS)), ...place.map((l) => join(l, LOCATION_FIELDS))].join('. '),
  );
}

export function reviewShot(shot: Shot, index: number, project: Project): ItemReview {
  return {
    kind: 'shot', id: shot.id, title: `Shot ${index + 1}`,
    fields: reviewFields(shot, SHOT_FIELDS, project, shotHasMinor(shot, project)),
  };
}

export function reviewProject(project: Project): ItemReview[] {
  const minorShots = project.shots.filter((s) => shotHasMinor(s, project));
  return [
    ...project.characters.map((c): ItemReview => ({
      kind: 'character', id: c.id, title: c.name || 'Unnamed character',
      fields: reviewFields(
        c, CHARACTER_FIELDS, project,
        mentionsMinor(join(c, CHARACTER_FIELDS)) || minorShots.some((s) => s.characterIds.includes(c.id)),
      ),
    })),
    ...project.locations.map((l): ItemReview => ({
      kind: 'location', id: l.id, title: l.name || 'Unnamed location',
      fields: reviewFields(
        l, LOCATION_FIELDS, project,
        mentionsMinor(join(l, LOCATION_FIELDS)) || minorShots.some((s) => s.locationId === l.id),
      ),
    })),
    ...project.shots.map((s, i) => reviewShot(s, i, project)),
  ].filter((r) => r.fields.length);
}

export const itemSeverity = (item: ItemReview) => worstSeverity(item.fields.flatMap((f) => f.result.findings));
export const canRewrite = (item: ItemReview): boolean => item.fields.some((f) => f.result.changed);

/** Applies every available rewrite for the given items in one step. */
export function applyRewrites(project: Project, items: ItemReview[]): Project {
  const patches = new Map(
    items.map((i) => [`${i.kind}:${i.id}`, Object.fromEntries(i.fields.filter((f) => f.result.changed).map((f) => [f.key, f.result.output]))]),
  );
  const patch = <T extends { id: string }>(kind: ItemReview['kind'], x: T): T => {
    const p = patches.get(`${kind}:${x.id}`);
    return p ? { ...x, ...p } : x;
  };
  return {
    ...project,
    characters: project.characters.map((c) => patch('character', c)),
    locations: project.locations.map((l) => patch('location', l)),
    shots: project.shots.map((s) => patch('shot', s)),
  };
}
