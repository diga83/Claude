import { GENRE_PACKS, SHOT_BEATS, TONE_STYLES, type GenrePack } from '../../data/concepts';
import type { Concept, IdeaInput, Project, ShotDraft, ShotSize } from '../../types';
import { seededRandom, shuffled } from '../random';
import type { AIProvider } from './types';

const upperFirst = (s: string) => (s ? s[0].toUpperCase() + s.slice(1) : s);
const titleCase = (s: string) => s.split(/\s+/).map(upperFirst).join(' ');
/** "the Lighthouse" and "a lighthouse" both become "lighthouse". */
const cleanSeed = (seed: string) => seed.trim().replace(/^(?:the|an?)\s+/i, '').replace(/[{}]/g, '').slice(0, 60);

const fill = (template: string, slots: Record<string, string>) =>
  template
    .replace(/\{(\w+)\}/g, (_, key: string) => slots[key] ?? '')
    .replace(/(^|[.!?:]\s+)([a-z])/g, (_, lead: string, c: string) => lead + c.toUpperCase());

const packFor = (genre: string): GenrePack => GENRE_PACKS[genre as keyof typeof GENRE_PACKS] ?? GENRE_PACKS.Drama;
const styleFor = (tone: string) => TONE_STYLES[tone as keyof typeof TONE_STYLES] ?? TONE_STYLES.Intimate;

const AUDIENCE_NOTES: Record<string, string> = {
  'Kids and family': 'Keep the threat gentle and the faces readable.',
  'Social feed viewers': 'Land it inside the first two seconds.',
  'Young adults': 'Start mid-moment, no preamble.',
  'Festival crowd': 'Hold the frame longer than is comfortable.',
};

export function mockConcepts(input: IdeaInput): Concept[] {
  const pack = packFor(input.genre);
  const seed = cleanSeed(input.seed);
  const random = seededRandom([input.genre, input.tone, input.audience, seed.toLowerCase(), input.variation].join('|'));
  const premises = shuffled(pack.premises, random);
  const leads = shuffled(pack.leads, random);
  const places = shuffled(pack.places, random);
  const objects = shuffled(pack.objects, random);
  const style = styleFor(input.tone);

  return premises.slice(0, Math.min(5, Math.max(3, input.count))).map((p, i) => {
    const { lead, role, ...character } = leads[i % leads.length];
    // Offset by one lap so a repeated lead does not land in the same place twice.
    const { place, ...location } = places[(i + Math.floor(i / leads.length)) % places.length];
    const object = seed || objects[i % objects.length];
    const slots = { lead, role, name: character.name, place, obj: object, Obj: titleCase(object) };
    return {
      title: fill(p.title, slots),
      logline: fill(p.logline, slots),
      hook: fill(p.hook, slots),
      ending: fill(p.ending, slots),
      motif: object,
      note: AUDIENCE_NOTES[input.audience],
      lead: { ...character, lighting: style.lighting[i % style.lighting.length] },
      place: location,
    };
  });
}

export function mockShots(project: Project, durations: number[]): ShotDraft[] {
  const style = styleFor(project.tone);
  const lead = project.characters[0]?.name.trim() ?? '';
  const place = project.locations[0]?.name.trim() ?? '';
  const slots = { subject: lead || 'A lone figure', place: place || 'The location', obj: project.motif.trim() || 'object at the centre of the story' };
  const count = durations.length;
  const used = { setup: 0, build: 0, turn: 0 };

  return durations.map((_, i) => {
    const common = {
      lighting: style.lighting[i % style.lighting.length],
      lens: style.lens[i % style.lens.length],
      audio: style.audio[i % style.audio.length],
      avoid: 'text overlays, watermarks, extra fingers',
      location: place,
    };
    const tagged = (action: string) => (lead && action.includes(lead) ? [lead] : []);
    if (i === 0 && project.hook) {
      const action = project.hook;
      return { ...common, size: 'CU', movement: 'Slow push in', action, characters: tagged(action) };
    }
    if (i === count - 1 && count > 1 && project.ending) {
      const action = project.ending;
      return { ...common, size: 'WS', movement: 'Slow pull back', action, characters: tagged(action) };
    }
    const position = count > 1 ? i / (count - 1) : 0;
    const phase = position < 0.3 ? 'setup' : position < 0.7 ? 'build' : 'turn';
    const beats = SHOT_BEATS[phase];
    const beat = beats[used[phase]++ % beats.length];
    const action = fill(beat.action, slots);
    return { ...common, size: beat.size as ShotSize, movement: beat.move, action, characters: tagged(action) };
  });
}

export const mockProvider: AIProvider = {
  generateConcepts: async (input) => mockConcepts(input),
  draftShots: async (project, durations) => mockShots(project, durations),
};
