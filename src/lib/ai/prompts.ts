import { SHOT_SIZES } from '../../data/options';
import type { Concept, IdeaInput, Project, ShotDraft } from '../../types';
import { characterAnchor, locationAnchor } from '../promptBuilder';

/** Prompts, schemas and response validation shared by every remote provider. */
export interface ModelRequest<T> {
  system: string;
  user: string;
  schema: Record<string, unknown>;
  parse: (json: unknown) => T;
}

const text = { type: 'string' };
const object = (properties: Record<string, unknown>) => ({
  type: 'object', properties, required: Object.keys(properties), additionalProperties: false,
});

const SYSTEM =
  'You are a development producer and storyboard artist for short films made with text-to-video models. ' +
  'Write concrete, visible, filmable detail. Keep content suitable for mainstream video models. ' +
  'Reply with JSON only, matching the requested shape.';

const asObject = (v: unknown): Record<string, unknown> => (typeof v === 'object' && v !== null ? (v as Record<string, unknown>) : {});
const asText = (v: unknown): string => (typeof v === 'string' ? v.trim() : '');
const asList = (json: unknown, key: string): Record<string, unknown>[] => {
  const items = Array.isArray(json) ? json : asObject(json)[key];
  if (!Array.isArray(items) || !items.length) throw new Error(`The model's reply had no "${key}" list. Try again.`);
  return items.map(asObject);
};

export function conceptRequest(input: IdeaInput): ModelRequest<Concept[]> {
  return {
    system: SYSTEM,
    user: [
      `Pitch ${input.count} distinct short film concepts.`,
      `Genre: ${input.genre}`, `Tone: ${input.tone}`, `Audience: ${input.audience}`,
      input.seed.trim() && `Seed keyword to build around: ${input.seed.trim()}`,
      input.variation > 0 && `This is batch ${input.variation + 1}, so avoid the most obvious ideas.`,
      '',
      'Return {"concepts": [{"title", "logline", "hook", "ending", "motif", "lead": {"name", "anchors", "wardrobe", "lighting"}, "place": {"name", "anchors", "dressing", "lighting"}}]}.',
      'hook: the opening image, as one filmable moment. ending: the final beat. motif: the prop or image the story turns on, two or three words.',
      'anchors: physical details that stay the same in every shot. lighting: the baseline light for that person or place.',
    ].filter((l) => l !== false).join('\n'),
    schema: object({
      concepts: {
        type: 'array',
        items: object({
          title: text, logline: text, hook: text, ending: text, motif: text,
          lead: object({ name: text, anchors: text, wardrobe: text, lighting: text }),
          place: object({ name: text, anchors: text, dressing: text, lighting: text }),
        }),
      },
    }),
    parse: (json) => {
      const concepts = asList(json, 'concepts').flatMap((c): Concept[] => {
        const lead = asObject(c.lead);
        const place = asObject(c.place);
        const concept: Concept = {
          title: asText(c.title), logline: asText(c.logline), hook: asText(c.hook), ending: asText(c.ending), motif: asText(c.motif),
          ...(asText(lead.name) && { lead: { name: asText(lead.name), anchors: asText(lead.anchors), wardrobe: asText(lead.wardrobe), lighting: asText(lead.lighting) } }),
          ...(asText(place.name) && { place: { name: asText(place.name), anchors: asText(place.anchors), dressing: asText(place.dressing), lighting: asText(place.lighting) } }),
        };
        return concept.title && concept.logline ? [concept] : [];
      });
      if (!concepts.length) throw new Error('The model returned concepts without titles or loglines. Try again.');
      return concepts.slice(0, input.count);
    },
  };
}

export function shotRequest(project: Project, durations: number[]): ModelRequest<ShotDraft[]> {
  const existing = project.shots.map((s, i) => (s.action.trim() ? `Shot ${i + 1} is already written: ${s.action.trim()}` : '')).filter(Boolean);
  return {
    system: SYSTEM,
    user: [
      `Storyboard this film as exactly ${durations.length} shots.`,
      `Title: ${project.title}`, `Logline: ${project.logline}`, `Opening hook: ${project.hook}`, `Ending: ${project.ending}`, `Motif: ${project.motif}`,
      `Genre: ${project.genre}. Tone: ${project.tone}. Audience: ${project.audience}. Aspect ratio: ${project.aspectRatio}.`,
      `Shot durations in seconds, in order: ${durations.join(', ')}`,
      project.characters.length ? `Characters:\n${project.characters.map((c) => `- ${characterAnchor(c)}`).join('\n')}` : 'No characters defined yet.',
      project.locations.length ? `Locations:\n${project.locations.map((l) => `- ${locationAnchor(l)}`).join('\n')}` : 'No locations defined yet.',
      ...existing,
      '',
      'Return {"shots": [{"size", "movement", "lighting", "lens", "action", "audio", "avoid", "characters", "location"}]}.',
      `size is one of ${SHOT_SIZES.map((s) => s.value).join(', ')}. movement is one camera move. avoid is a comma-separated list.`,
      'characters and location use the exact names above, or an empty list and an empty string.',
      'Each action is one subject doing one thing that fits the duration. Do not repeat the character or location descriptions in it.',
    ].join('\n'),
    schema: object({
      shots: {
        type: 'array',
        items: object({
          size: { type: 'string', enum: SHOT_SIZES.map((s) => s.value) },
          movement: text, lighting: text, lens: text, action: text, audio: text, avoid: text,
          characters: { type: 'array', items: text }, location: text,
        }),
      },
    }),
    parse: (json) =>
      asList(json, 'shots').slice(0, durations.length).map((s) => ({
        size: SHOT_SIZES.find((x) => x.value === s.size)?.value ?? 'MS',
        movement: asText(s.movement), lighting: asText(s.lighting), lens: asText(s.lens),
        action: asText(s.action), audio: asText(s.audio),
        avoid: Array.isArray(s.avoid) ? s.avoid.map(asText).filter(Boolean).join(', ') : asText(s.avoid),
        characters: Array.isArray(s.characters) ? s.characters.map(asText).filter(Boolean) : [],
        location: asText(s.location),
      })),
  };
}

/** Accepts bare JSON, fenced JSON, or JSON with a sentence around it. */
export function extractJson(reply: string): unknown {
  const fenced = /```(?:json)?\s*([\s\S]*?)```/.exec(reply)?.[1];
  const starts = [reply.indexOf('{'), reply.indexOf('[')].filter((i) => i >= 0);
  const start = starts.length ? Math.min(...starts) : 0;
  const end = Math.max(reply.lastIndexOf('}'), reply.lastIndexOf(']'));
  for (const candidate of [reply, fenced, reply.slice(start, end + 1)]) {
    if (!candidate?.trim()) continue;
    try {
      return JSON.parse(candidate);
    } catch {
      // Try the next shape.
    }
  }
  throw new Error('The model did not return valid JSON. Try again, or switch model.');
}
