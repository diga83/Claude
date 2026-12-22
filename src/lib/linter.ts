import type { Project, Shot } from '../types';

export type LintSeverity = 'error' | 'warning' | 'tip';
export interface LintIssue {
  rule:
    | 'missing-action' | 'missing-subject' | 'unanchored-pronoun' | 'overloaded-motion' | 'stacked-camera'
    | 'static-conflict' | 'lighting-conflict' | 'framing-mismatch' | 'avoid-conflict' | 'avoid-negation'
    | 'dialogue-length' | 'long-clip' | 'vague-words';
  severity: LintSeverity;
  message: string;
  fix: string;
}

export type LintContext = Pick<Project, 'characters' | 'locations' | 'lockPrompts'>;

const words = (list: string) => new RegExp(`\\b(?:${list})\\b`, 'i');

/* ---------- Motion ---------- */

const VERBS =
  'walk run sprint jump leap climb crawl spin turn dance fight punch kick throw catch grab open close push pull lift drop fall slide dive swim ride drive fly chase dodge duck roll stand sit kneel enter exit leave reach pick draw swing strike stumble trip land crash smash break pour drink eat wave nod shake hug kiss march jog skate vault tumble stagger lunge whirl wade unlock slam step stop pause rise lean bend hurl scramble flip race rush bolt escape pack write type point look stare watch smile laugh cry shout whisper'.split(' ');
const IRREGULAR: Record<string, string[]> = {
  run: ['ran'], fight: ['fought'], throw: ['threw', 'thrown'], catch: ['caught'], fall: ['fell'], slide: ['slid'],
  swim: ['swam'], ride: ['rode'], drive: ['drove'], fly: ['flew'], stand: ['stood'], sit: ['sat'], kneel: ['knelt'],
  leave: ['left'], draw: ['drew'], swing: ['swung'], strike: ['struck'], break: ['broke'], drink: ['drank'],
  eat: ['ate'], shake: ['shook'], rise: ['rose'], write: ['wrote'], spin: ['spun'],
};
/** Held poses and expressions: real subjects do these without using up a clip. */
const STILL = new Set('stand sit kneel stop pause look stare watch smile lean point nod whisper cry laugh'.split(' '));

const VERB_FORMS = new Map<string, string>();
for (const v of VERBS) {
  const stem = v.endsWith('e') ? v.slice(0, -1) : v;
  const doubled = /[^aeiou][aeiou][bdgmnpt]$/.test(v) ? v + v[v.length - 1] : stem;
  const third = /(?:s|sh|ch|x|z)$/.test(v) ? `${v}es` : /[^aeiou]y$/.test(v) ? `${v.slice(0, -1)}ies` : `${v}s`;
  for (const form of [v, third, `${stem}ing`, `${doubled}ing`, `${stem}ed`, `${doubled}ed`, ...(IRREGULAR[v] ?? [])])
    VERB_FORMS.set(form, v);
}

const DETERMINERS = new Set('a an the his her their its my your our this that these those each every some no one two three'.split(' '));
const PREPOSITIONS = new Set('through across into onto over under toward towards down up along around from to at in on off past out behind between beside by with without against away back forward forwards before after'.split(' '));
const PRONOUNS = new Set('he she they it him her them we i you someone'.split(' '));
const isAdverb = (w: string) => /ly$/.test(w) || /^(?:fast|hard|then|still|again|home|alone|together)$/.test(w);

const tokenize = (text: string) => text.toLowerCase().match(/[a-z][a-z'-]*/g) ?? [];

/** Distinct physical actions, ignoring nouns ("a run", "the walk") and held poses. */
export function countActionBeats(action: string): string[] {
  const tokens = tokenize(action);
  const beats: string[] = [];
  tokens.forEach((t, i) => {
    const base = VERB_FORMS.get(t);
    if (!base || STILL.has(base)) return;
    const prev = tokens[i - 1];
    const next = tokens[i + 1];
    if (prev && DETERMINERS.has(prev)) return; // "the run", "her broken watch"
    // "a long walk" is a noun; "the two guards run" (plural before it) is a verb.
    if (t === base && prev && !prev.endsWith('s') && tokens[i - 2] && DETERMINERS.has(tokens[i - 2]) && !isGrammarWord(prev)) return;
    if (/(?:ing|ed)$/.test(t) && next && !isGrammarWord(next) && prev && PREPOSITIONS.has(prev)) return; // "past parked cars"
    if (prev && PREPOSITIONS.has(prev) && t === base && prev !== 'to') return; // "at rest", "on top"
    if (!beats.includes(base)) beats.push(base);
  });
  return beats;
}

const isGrammarWord = (w: string) => DETERMINERS.has(w) || PREPOSITIONS.has(w) || PRONOUNS.has(w) || isAdverb(w) || w === 'and';

const CAMERA_MOVES: [string, RegExp][] = [
  ['push in', words('push(?:es|ing)?[- ]in|dolly[- ]in|dollies in|zoom(?:s|ing)?[- ]in|crash zoom')],
  ['pull back', words('pull(?:s|ing)?[- ](?:back|out)|dolly[- ]out|zoom(?:s|ing)?[- ]out')],
  ['pan', words('pan(?:s|ning)?')],
  ['tilt', words('tilt(?:s|ing)?')],
  ['crane', words('crane(?:s)?|craning|jib|boom (?:up|down)|pedestal')],
  ['orbit', words('orbit(?:s|ing)?|arc(?:s|ing)?|360')],
  ['track', words('track(?:s|ing)?|follow(?:s|ing)?|steadicam|truck(?:s|ing)?')],
  ['fly', words('drone|fly-?(?:over|through|by)|aerial move')],
  ['roll', words('barrel roll|camera roll|dutch roll')],
];
const STATIC = words('static|locked[- ]off|locked|tripod|stationary|no movement');

export const findCameraMoves = (text: string): string[] => CAMERA_MOVES.filter(([, re]) => re.test(text)).map(([name]) => name);

/** How many moves (subject plus camera) a clip of this length can carry. */
export const motionBudget = (seconds: number): number => Math.max(2, Math.floor(seconds / 2) + 1);

/* ---------- Subject ---------- */

function subjectProblem(shot: Shot, ctx: LintContext): LintIssue | null {
  if (shot.characterIds.some((id) => ctx.characters.some((c) => c.id === id))) return null;
  const names = [...ctx.characters, ...ctx.locations].map((x) => x.name.trim().toLowerCase()).filter(Boolean);
  const text = shot.action.toLowerCase();
  if (names.some((n) => new RegExp(`(?:^|[^a-z0-9])${n.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}(?![a-z0-9])`).test(text))) return null;

  const tokens = tokenize(shot.action).filter((t, i) => !(i === 0 && /ly$/.test(t)));
  const [first, second] = tokens;
  if (!first) return null;
  if (/^(?:he|she|they|it|him|her|them|someone)$/.test(first) && !(first === 'her' && second && !isGrammarWord(second)))
    return {
      rule: 'unanchored-pronoun',
      severity: 'warning',
      message: `"${first[0].toUpperCase() + first.slice(1)}" has nobody to refer to. Each shot is generated on its own.`,
      fix: 'Tag a character from the Bible, or describe the person in the action.',
    };

  const isVerb = VERB_FORMS.has(first) || /ing$/.test(first);
  const startsWithVerb = isVerb && (!second || isGrammarWord(second));
  // "Walking through the forest, a soldier stops": the subject follows the comma.
  const subjectAfterComma = /,\s*(?:a|an|the|two|three|his|her|their)\s+\w+/i.test(shot.action) || /,\s*[A-Z][a-z]+/.test(shot.action);
  if (startsWithVerb && !subjectAfterComma)
    return {
      rule: 'missing-subject',
      severity: 'error',
      message: 'The action has no subject, so the model will invent one.',
      fix: 'Say who or what does this, or tag a character from the Bible.',
    };
  return null;
}

/* ---------- Lighting ---------- */

type LightTag = 'night' | 'midday' | 'golden' | 'high-key' | 'low-key' | 'hard' | 'soft' | 'warm' | 'cool';
const LIGHT_TAGS: [LightTag, RegExp][] = [
  ['night', words('night(?:time)?|midnight|moonlight|moonlit|starlight')],
  ['midday', words('midday|noon|broad daylight|daylight|sunny|bright sun(?:light|shine)?|overcast')],
  ['golden', words('golden hour|sunset|sunrise|dawn|dusk|magic hour')],
  ['high-key', words('high[- ]key|evenly lit|bright and even|flat lighting')],
  ['low-key', words('low[- ]key|chiaroscuro|pitch[- ]black|near[- ]darkness|noir')],
  ['hard', words('hard (?:light|sun|key|source|shadows?)|harsh|single hard')],
  ['soft', words('soft (?:light|key|source|shadows?|window|daylight)|diffused?|softbox')],
  ['warm', words('warm|tungsten|amber|candlelight|candlelit')],
  ['cool', words('cool|cold|icy|blue hour')],
];
const LIGHT_CONFLICTS: { a: LightTag; b: LightTag; severity: LintSeverity; mixable?: boolean }[] = [
  { a: 'night', b: 'midday', severity: 'error' },
  { a: 'night', b: 'golden', severity: 'warning' },
  { a: 'midday', b: 'golden', severity: 'warning' },
  { a: 'high-key', b: 'low-key', severity: 'error' },
  { a: 'hard', b: 'soft', severity: 'warning', mixable: true },
  { a: 'warm', b: 'cool', severity: 'warning', mixable: true },
];
/** Words showing that two qualities belong to different sources, or are deliberate. */
const MIXED_SOURCES = words('key|fill|rim|back ?light|kicker|practicals?|contrast(?:ing)?|against|mixed|versus|while|falloff|and then|fades?|shifts?|turns? to');

const lightTags = (text: string): Set<LightTag> => {
  const clean = text.replace(/day[- ]for[- ]night|daylight[- ]balanced|midday meal|night ?club/gi, ' ');
  return new Set(LIGHT_TAGS.filter(([, re]) => re.test(clean)).map(([tag]) => tag));
};

function lightingProblems(shot: Shot, ctx: LintContext): LintIssue[] {
  const place = ctx.lockPrompts ? ctx.locations.find((l) => l.id === shot.locationId) : undefined;
  const sources = [
    { label: 'the shot lighting', text: shot.lighting },
    { label: 'the action', text: shot.action },
    ...(place ? [{ label: `the ${place.name || 'location'} baseline`, text: place.lighting }] : []),
  ].map((s) => ({ ...s, tags: lightTags(s.text) }));
  const everything = sources.map((s) => s.text).join(' ');

  return LIGHT_CONFLICTS.flatMap(({ a, b, severity, mixable }) => {
    // Hard/soft and warm/cool describe lamps, so only the lighting fields count.
    const pool = mixable ? sources.filter((s) => s.label !== 'the action') : sources;
    const hasA = pool.find((s) => s.tags.has(a));
    const hasB = pool.find((s) => s.tags.has(b));
    if (!hasA || !hasB || (mixable && MIXED_SOURCES.test(everything))) return [];
    const where = hasA === hasB ? `both in ${hasA.label}` : `${a} in ${hasA.label}, ${b} in ${hasB.label}`;
    return [{
      rule: 'lighting-conflict' as const,
      severity,
      message: `Contradictory lighting: ${a} and ${b} (${where}).`,
      fix: mixable ? 'Pick one, or say which source is which, such as "warm key, cool fill".' : 'Pick one so the model does not average them.',
    }];
  });
}

/* ---------- Everything else ---------- */

const FINE_DETAIL = words('tears?|eyelash(?:es)?|pupils?|iris|lips? (?:tremble|quiver)s?|fingertips?|freckles?|goosebumps');
const WHOLE_BODY = new Set('walk run sprint jump leap climb dance march jog vault dive chase'.split(' '));
const VAGUE = /\b(?:epic|awesome|amazing|beautiful|stunning|cool-looking|incredible|breathtaking)\b/gi;

export function lintShot(shot: Shot, ctx: LintContext): LintIssue[] {
  const issues: LintIssue[] = [];
  const add = (rule: LintIssue['rule'], severity: LintSeverity, message: string, fix: string) =>
    issues.push({ rule, severity, message, fix });

  const beats = countActionBeats(shot.action);
  if (!shot.action.trim()) add('missing-action', 'error', 'No action yet, so there is nothing to generate.', 'Describe one subject doing one thing.');
  else {
    const subject = subjectProblem(shot, ctx);
    if (subject) issues.push(subject);
  }

  // Camera moves are read from the action only when it mentions the camera, so "frying pan" is safe.
  const cameraClauses = shot.action.split(/[.;,]/).filter((c) => /\bcamera\b/i.test(c)).join('. ');
  const moves = findCameraMoves(`${shot.movement}. ${cameraClauses}`);
  const budget = motionBudget(shot.duration);
  const load = beats.length + moves.length;
  if (load > budget)
    add(
      'overloaded-motion', load > budget + 1 ? 'error' : 'warning',
      `${load} moves in ${shot.duration}s (${[...beats, ...moves.map((m) => `camera ${m}`)].join(', ')}). This length carries about ${budget}.`,
      'Split the shot, lengthen it, or drop a move.',
    );
  if (moves.length > 1 && shot.duration <= 6)
    add('stacked-camera', 'warning', `The camera is asked to ${moves.join(' and ')} in one short clip.`, 'Keep one camera move per shot.');
  if (STATIC.test(shot.movement) && moves.length)
    add('static-conflict', 'error', `The camera is both static and moving (${moves.join(', ')}).`, 'Choose one.');

  issues.push(...lightingProblems(shot, ctx));

  if ((shot.size === 'WS' || shot.size === 'EWS') && FINE_DETAIL.test(shot.action))
    add('framing-mismatch', 'warning', `Small detail will not read in a ${shot.size}.`, 'Go to CU or ECU, or move the detail to its own shot.');
  const body = beats.filter((b) => WHOLE_BODY.has(b));
  if (shot.size === 'ECU' && body.length)
    add('framing-mismatch', 'warning', `Full-body movement (${body.join(', ')}) falls outside an ECU.`, 'Widen to MS or WS, or describe the detail you want to see.');

  const avoidTerms = shot.avoid.split(/[,;\n]/).map((t) => t.trim()).filter(Boolean);
  const wanted = `${shot.action} ${shot.lighting} ${shot.movement} ${shot.lens}`.toLowerCase();
  const clash = avoidTerms.filter((t) => new RegExp(`(?:^|[^a-z0-9])${t.toLowerCase().replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}(?![a-z0-9])`).test(wanted));
  if (clash.length) add('avoid-conflict', 'error', `You both ask for and avoid: ${clash.join(', ')}.`, 'Remove it from one side.');
  const negated = avoidTerms.filter((t) => /^(?:no|not|don't|avoid|without)\b/i.test(t));
  if (negated.length) add('avoid-negation', 'tip', `"${negated[0]}" is a double negative in an avoid list.`, 'List the thing itself, for example "blur".');

  const spoken = [...shot.audio.matchAll(/["\u201c]([^"\u201d]+)["\u201d]/g)].flatMap((m) => m[1].trim().split(/\s+/)).length;
  if (spoken > shot.duration * 3)
    add('dialogue-length', 'warning', `${spoken} words of dialogue will not fit in ${shot.duration}s.`, `Trim to about ${Math.floor(shot.duration * 2.5)} words or extend the shot.`);
  if (shot.duration > 10)
    add('long-clip', 'tip', `${shot.duration}s is longer than many video models generate in one clip.`, 'Check your tool, or split the shot in two.');
  const vague = [...new Set([...shot.action.matchAll(VAGUE)].map((m) => m[0].toLowerCase()))];
  if (vague.length) add('vague-words', 'tip', `"${vague.join('", "')}" gives the model nothing to draw.`, 'Swap in something visible.');

  const order: Record<LintSeverity, number> = { error: 0, warning: 1, tip: 2 };
  return issues.sort((a, b) => order[a.severity] - order[b.severity]);
}
