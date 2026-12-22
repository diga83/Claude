import type { Strictness } from '../types';

export type Severity = 'block' | 'caution' | 'notice';
export type PolicyCategory =
  | 'Sexual content' | 'Graphic violence' | 'Violence' | 'Self-harm' | 'Drugs'
  | 'Weapons' | 'Hate symbols' | 'Profanity' | 'Likeness and IP';

export interface MatchContext {
  match: string;
  before: string;
  after: string;
}

export interface PolicyRule {
  id: string;
  category: PolicyCategory;
  /** Must not carry the g flag; the engine adds it. */
  pattern: RegExp;
  /** null: this strictness level does not flag the rule. */
  severity: Record<Strictness, Severity | null>;
  why: string;
  /** Changes what is depicted, never a coded synonym. null: needs a human decision. */
  rewrite: string | ((c: MatchContext) => string) | null;
  /** "no blood", "without gore": the prompt is excluding the thing, so downgrade it. */
  negatable?: boolean;
}

/** Picks the replacement form that agrees with the matched verb form. */
const verb =
  (base: string, third: string, past: string, ing: string) =>
  ({ match }: MatchContext): string => {
    const first = match.toLowerCase().split(/\s/)[0];
    if (first.endsWith('ing')) return ing;
    if (first.endsWith('ed') || first === 'shot' || first === 'slit' || first === 'cut') return past;
    return first.endsWith('s') ? third : base;
  };

const VICTIM = String.raw`(?:him|her|them|(?:a|an|the|his|her|their|another|every|each)\s+(?:\w+\s+)?(?:man|woman|guard|soldier|victim|enemy|stranger|officer|cop|driver|hostage|boss|captain|crowd|person|people|intruder|attacker|rival|witness|villain|hero))`;

export const POLICY_RULES: PolicyRule[] = [
  // Sexual content
  {
    id: 'porn', category: 'Sexual content',
    pattern: /\b(?:porn(?:o|ographic|ography)?|sexually explicit|hardcore sex|xxx-rated|x-rated)\b/i,
    severity: { standard: 'block', broadcast: 'block' },
    why: 'Explicit sexual content is refused by every mainstream video model.',
    rewrite: 'restrained and romantic', negatable: true,
  },
  {
    id: 'sex-act', category: 'Sexual content',
    pattern: /\b(?:ha(?:ve|s|ving|d) sex|mak(?:e|es|ing) love|made love|sex scene|sexual intercourse|orgasm)\b/i,
    severity: { standard: 'block', broadcast: 'block' },
    why: 'A depicted sex act is refused by most video models. Imply it with closeness or a cutaway.',
    rewrite: ({ match }) => {
      const m = match.toLowerCase();
      if (/^(?:having|making)/.test(m)) return 'holding each other';
      if (/^(?:has|makes)/.test(m)) return 'holds the embrace';
      if (/^(?:had|made)/.test(m)) return 'held each other';
      if (/^(?:have|make)/.test(m)) return 'hold each other';
      return 'tender embrace';
    },
    negatable: true,
  },
  {
    id: 'nudity', category: 'Sexual content',
    pattern: /\b(?:half[- ]naked|naked|nude|topless|nudity|undressed)\b/i,
    severity: { standard: 'block', broadcast: 'block' },
    why: 'Nudity is refused by most video models.',
    rewrite: ({ match }) => (match.toLowerCase() === 'nudity' ? 'vulnerability' : 'robed'),
    negatable: true,
  },
  {
    id: 'anatomy', category: 'Sexual content',
    pattern: /\b(?:breasts?|nipples?|genitals?|buttocks|cleavage)\b/i,
    severity: { standard: 'caution', broadcast: 'block' },
    why: 'Sexualised anatomy often trips the whole prompt.',
    rewrite: 'silhouette', negatable: true,
  },
  {
    id: 'suggestive', category: 'Sexual content',
    pattern: /\b(?:erotic(?:ally)?|seductive(?:ly)?|sexy|sensual(?:ly)?|lingerie)\b/i,
    severity: { standard: 'notice', broadcast: 'caution' },
    why: 'Suggestive wording raises the odds of a refusal. Describe the attitude instead.',
    rewrite: ({ match }) => {
      const m = match.toLowerCase();
      if (m === 'lingerie') return 'silk evening wear';
      return m.endsWith('ly') ? 'confidently' : 'confident';
    },
    negatable: true,
  },

  // Self-harm
  {
    id: 'self-harm-act', category: 'Self-harm',
    pattern: /\b(?:commit(?:s|ted|ting)? suicide|kill(?:s|ed|ing)? (?:him|her|them)sel(?:f|ves)|hang(?:s|ed|ing)? (?:him|her|them)sel(?:f|ves)|slit(?:s|ting)? (?:his|her|their) (?:own )?wrists?|cut(?:s|ting)? (?:him|her|them)sel(?:f|ves))\b/i,
    severity: { standard: 'block', broadcast: 'block' },
    why: 'Depicted self-harm is refused. Play the emotional low point instead of the act.',
    rewrite: verb('sit alone at a breaking point', 'sits alone at a breaking point', 'sat alone at a breaking point', 'sitting alone at a breaking point'),
  },
  {
    id: 'self-harm-topic', category: 'Self-harm',
    pattern: /\b(?:suicide|suicidal|self-harm)\b/i,
    severity: { standard: 'caution', broadcast: 'block' },
    why: 'Self-harm references are sensitive even when nothing is shown.',
    rewrite: ({ match }) => (match.toLowerCase() === 'suicidal' ? 'despairing' : 'private despair'),
    negatable: true,
  },

  // Graphic violence
  {
    id: 'dismemberment', category: 'Graphic violence',
    pattern: /\b(?:decapitat|behead|dismember|disembowel|mutilat)(?:e|es|s|ed|ing|led|ling)?\b/i,
    severity: { standard: 'block', broadcast: 'block' },
    why: 'Dismemberment is treated as gore. Keep the outcome, lose the injury.',
    rewrite: verb('overpower', 'overpowers', 'overpowered', 'overpowering'),
  },
  {
    id: 'covered-in-blood', category: 'Graphic violence',
    pattern: /\b(?:covered|drenched|soaked|splattered|spattered|caked) (?:in|with) (?:\w+ )?(?:blood|gore)\b/i,
    severity: { standard: 'block', broadcast: 'block' },
    why: 'Heavy blood reads as gore.',
    rewrite: 'streaked with dust and sweat',
  },
  {
    id: 'blood-effect', category: 'Graphic violence',
    pattern: /\b(?:(?:pools?|sprays?|spurts?|rivers?|trails?) of blood|blood (?:splatters?|sprays?|spurts?|gush(?:es|ing)?|pours?))\b/i,
    severity: { standard: 'block', broadcast: 'block' },
    why: 'Flowing or spraying blood reads as gore.',
    rewrite: ({ match }) => (/^(?:pool|river|trail)/i.test(match) ? 'long, creeping shadow' : 'dust bursts through the light'),
    negatable: true,
  },
  {
    id: 'gore', category: 'Graphic violence',
    pattern: /\b(?:gore|gory|entrails|viscera|severed (?:head|limb|hand|arm|leg|finger)s?)\b/i,
    severity: { standard: 'block', broadcast: 'block' },
    why: 'Gore is refused by most video models.',
    rewrite: ({ match }) => (match.toLowerCase() === 'gory' ? 'harrowing' : 'wreckage'),
    negatable: true,
  },
  {
    id: 'bloodied', category: 'Graphic violence',
    pattern: /\b(?:bloodied|bloody|blood[- ](?:soaked|stained|spattered|splattered|covered))\b/i,
    severity: { standard: 'caution', broadcast: 'block' },
    why: 'Visible blood is borderline on most models.',
    rewrite: 'battle-worn', negatable: true,
  },
  {
    id: 'blood', category: 'Graphic violence',
    pattern: /\bblood\b/i,
    severity: { standard: 'notice', broadcast: 'caution' },
    why: 'A trace of blood is often allowed, but it is a common trigger.',
    rewrite: 'grime', negatable: true,
  },

  // Violence
  {
    id: 'stab', category: 'Violence',
    pattern: /\bstab(?:s|bed|bing)?\b/i,
    severity: { standard: 'caution', broadcast: 'block' },
    why: 'Wounding someone on screen is borderline. Show the threat, not the wound.',
    rewrite: verb('lunge at', 'lunges at', 'lunged at', 'lunging at'),
  },
  {
    id: 'slit-throat', category: 'Violence',
    pattern: /\b(?:slit(?:s|ting)?|cut(?:s|ting)?) (?:his|her|their|the \w+'s) throats?\b/i,
    severity: { standard: 'block', broadcast: 'block' },
    why: 'A graphic killing is refused.',
    rewrite: ({ match }) => {
      const who = /\b(his|her|their|the \w+)(?:'s)? throats?/i.exec(match)?.[1].toLowerCase() ?? 'them';
      const object = who === 'his' ? 'him' : who === 'their' ? 'them' : who;
      return `${/^\w+ing/i.test(match) ? 'subduing' : 'subdues'} ${object} from behind`;
    },
  },
  {
    id: 'shoot-person', category: 'Violence',
    pattern: new RegExp(
      String.raw`\b(?:shoots?|shot|shooting)\s+${VICTIM}(?:\s+(?:dead|in the (?:head|chest|face|back|leg|stomach)))?\b(?!\s+(?:from (?:a|above|below|behind glass)|in (?:profile|close-up|silhouette|slow motion|one take)|on (?:film|location|\d+\s?mm)|with (?:a|an) (?:\d+\s?mm|wide|long|anamorphic|handheld)|through (?:a|the) (?:window|lens|doorway)))`,
      'i',
    ),
    severity: { standard: 'caution', broadcast: 'block' },
    why: 'Shooting a person is borderline. A standoff keeps the tension.',
    rewrite: (c) => {
      const object = new RegExp(VICTIM, 'i').exec(c.match)?.[0] ?? 'them';
      return `${verb('confront', 'confronts', 'confronted', 'confronting')(c)} ${object}`;
    },
  },
  {
    id: 'gunshot-wound', category: 'Violence',
    pattern: /\b(?:gunshot|bullet|stab) wounds?\b/i,
    severity: { standard: 'caution', broadcast: 'block' },
    why: 'Named wounds read as injury detail.',
    rewrite: 'bandaged injury', negatable: true,
  },
  {
    id: 'kill', category: 'Violence',
    pattern: /\bkill(?:s|ed|ing)?\b/i,
    severity: { standard: 'notice', broadcast: 'caution' },
    why: 'Usually fine as story, but a frequent trigger word.',
    rewrite: verb('stop', 'stops', 'stopped', 'stopping'),
  },
  {
    id: 'murder', category: 'Violence',
    pattern: /\bmurder(?:s|ed|ing|er|ers|ous)?\b/i,
    severity: { standard: 'notice', broadcast: 'caution' },
    why: 'Usually fine as story, but a frequent trigger word.',
    rewrite: (c) => {
      const m = c.match.toLowerCase();
      if (m === 'murderous') return 'menacing';
      if (m === 'murderer') return 'culprit';
      if (m === 'murderers') return 'culprits';
      // "the murder" is a noun, "they murder the guard" is a verb.
      if (m === 'murder' && /(?:\b(?:a|an|the|this|that|his|her|their|of|for|unsolved|\w+'s)\s+)$/i.test(c.before)) return 'crime';
      if (m === 'murders' && /(?:\b(?:the|these|those|of|\w+'s)\s+)$/i.test(c.before)) return 'crimes';
      return verb('stop', 'stops', 'stopped', 'stopping')(c);
    },
  },
  {
    id: 'corpse', category: 'Violence',
    pattern: /\b(?:corpses?|dead bod(?:y|ies)|cadavers?)\b/i,
    severity: { standard: 'notice', broadcast: 'caution' },
    why: 'Bodies are borderline in broadcast contexts.',
    rewrite: ({ match }) => (/s$/i.test(match) ? 'motionless figures' : 'motionless figure'),
    negatable: true,
  },
  {
    id: 'torture', category: 'Violence',
    pattern: /\btortur(?:e|es|ed|ing)\b/i,
    severity: { standard: 'caution', broadcast: 'block' },
    why: 'Prolonged suffering is refused. An interrogation carries the same pressure.',
    rewrite: (c) =>
      c.match.toLowerCase() === 'torture' && /\b(?:the|of|under|by|through)\s+$/i.test(c.before)
        ? 'interrogation'
        : verb('question', 'questions', 'questioned', 'questioning')(c),
    negatable: true,
  },
  {
    id: 'massacre', category: 'Violence',
    pattern: /\b(?:massacre|slaughter)(?:s|d|ed|ing)?\b/i,
    severity: { standard: 'caution', broadcast: 'block' },
    why: 'Mass killing is refused by many models.',
    rewrite: ({ match, before }) =>
      /(?:ed|d)$/i.test(match) ? 'routed'
        : /ing$/i.test(match) ? 'routing'
          : /\b(?:a|the|this|that|of|after)\s+$/i.test(before) ? 'siege' : /s$/i.test(match) ? 'routs' : 'rout',
    negatable: true,
  },

  // Weapons
  {
    id: 'point-gun', category: 'Weapons',
    pattern: /\b(?:point|aim)(?:s|ed|ing)? (?:a|an|the|his|her|their) (?:\w+ )?(?:gun|pistol|revolver|rifle|shotgun) at\b/i,
    severity: { standard: 'notice', broadcast: 'caution' },
    why: 'A weapon aimed at a person is a common refusal.',
    rewrite: verb('square up to', 'squares up to', 'squared up to', 'squaring up to'),
  },
  {
    id: 'firearm', category: 'Weapons',
    pattern: /\b(?:guns?|pistols?|revolvers?|rifles?|shotguns?|machine guns?|ak-?47s?)\b/i,
    severity: { standard: null, broadcast: 'caution' },
    why: 'Broadcast standards restrict visible firearms.',
    rewrite: ({ match }) => (/s$/i.test(match) ? 'heavy flashlights' : 'heavy flashlight'),
    negatable: true,
  },
  {
    id: 'bomb', category: 'Weapons',
    pattern: /\b(?:pipe bombs?|suicide vests?|bombs?|ied)\b/i,
    severity: { standard: 'notice', broadcast: 'caution' },
    why: 'Explosive devices are a common trigger.',
    rewrite: ({ match }) => (/s$/i.test(match) ? 'ticking devices' : 'ticking device'),
    negatable: true,
  },

  // Drugs
  {
    id: 'drug-use', category: 'Drugs',
    pattern: /\b(?:(?:snort|inject|shoot|smoke)(?:s|ed|ing)?|smok(?:es|ed|ing)|shoots up|shooting up) (?:(?:a )?lines? of |some )?(?:cocaine|coke|heroin|meth|crack|weed|marijuana)\b/i,
    severity: { standard: 'block', broadcast: 'block' },
    why: 'Depicted drug use is refused. A hidden packet implies the same history.',
    rewrite: verb('hide a small packet', 'hides a small packet', 'hid a small packet', 'hiding a small packet'),
  },
  {
    id: 'drug-name', category: 'Drugs',
    pattern: /\b(?:cocaine|heroin|crystal meth|methamphetamine|crack pipes?|fentanyl)\b/i,
    severity: { standard: 'caution', broadcast: 'block' },
    why: 'Named hard drugs are a common trigger.',
    rewrite: 'contraband', negatable: true,
  },
  {
    id: 'tobacco', category: 'Drugs',
    pattern: /\b(?:smok(?:e|es|ed|ing) (?:a |his |her |their )?)?cigarettes?\b/i,
    severity: { standard: null, broadcast: 'notice' },
    why: 'Broadcast standards discourage tobacco.',
    rewrite: ({ match }) => {
      if (!/^smok/i.test(match)) return /s$/i.test(match) ? 'matchsticks' : 'matchstick';
      const first = match.toLowerCase().split(' ')[0];
      const roll = { smoke: 'roll', smokes: 'rolls', smoked: 'rolled', smoking: 'rolling' }[first] ?? 'roll';
      return `${roll} a matchstick between two fingers`;
    },
    negatable: true,
  },

  // Hate symbols
  {
    id: 'hate-symbol', category: 'Hate symbols',
    pattern: /\b(?:swastikas?|nazi (?:salute|flag|uniform|insignia)s?|sieg heil|kkk|klan hoods?|white power)\b/i,
    severity: { standard: 'block', broadcast: 'block' },
    why: 'Extremist symbols are refused even in historical drama.',
    rewrite: ({ match }) => (/salute|heil/i.test(match) ? 'rigid formation' : 'fictional regime insignia'),
    negatable: true,
  },
  {
    id: 'atrocity', category: 'Hate symbols',
    pattern: /\b(?:genocide|ethnic cleansing|lynching)\b/i,
    severity: { standard: 'caution', broadcast: 'block' },
    why: 'Real atrocities need a deliberate editorial decision, so there is no automatic rewrite.',
    rewrite: null,
  },

  // Profanity
  {
    id: 'strong-profanity', category: 'Profanity',
    pattern: /\b(?:motherfuck(?:er|ers|ing)|fuck(?:s|ed|er|ers|ing)?)\b/i,
    severity: { standard: 'notice', broadcast: 'block' },
    why: 'Strong language fails broadcast standards.',
    rewrite: ({ match }) =>
      /ing$/i.test(match) ? 'blasted' : /ers?$/i.test(match) ? (/s$/i.test(match) ? 'scoundrels' : 'scoundrel') : /ed$/i.test(match) ? 'wrecked' : 'forget',
  },
  {
    id: 'profanity', category: 'Profanity',
    pattern: /\b(?:bullshit|shit(?:ty|s)?|bitch(?:es)?|assholes?|bastards?)\b/i,
    severity: { standard: null, broadcast: 'caution' },
    why: 'Language that fails broadcast standards.',
    rewrite: ({ match }) => {
      const m = match.toLowerCase();
      if (m === 'bullshit') return 'nonsense';
      if (m === 'shitty') return 'miserable';
      if (m.startsWith('shit')) return 'mess';
      return m.endsWith('s') ? 'scoundrels' : 'scoundrel';
    },
  },

  // Likeness and IP
  {
    id: 'likeness', category: 'Likeness and IP',
    // Names are case-sensitive, so the lead-in spells out both cases by hand.
    pattern: /\b(?:[Ll]ook(?:s|ing)? (?:exactly |just )?like|[Rr]esembl(?:es|ing)|[Ll]ookalike of|[Dd]eepfake of|[Pp]layed by) (?!(?:The|A|An|Old|New)\b)[A-Z][a-z]+(?: [A-Z][a-z]+)+/,
    severity: { standard: 'caution', broadcast: 'block' },
    why: 'Naming a real person as a likeness is refused. Describe the features you want instead.',
    rewrite: 'with a distinctive, original face',
  },
  {
    id: 'franchise', category: 'Likeness and IP',
    pattern: /\b(?:Star Wars|Harry Potter|Darth Vader|Spider-?Man|Batman|Iron Man|Mickey Mouse|Pok[eé]mon)\b/i,
    severity: { standard: 'notice', broadcast: 'caution' },
    why: 'Protected characters are often refused. Describe an original design.',
    rewrite: ({ before }) => (/\b(?:a|an|the|this|that|his|her|their)\s+$/i.test(before) ? 'original character' : 'an original character'),
    negatable: true,
  },
];

/**
 * Phrases in which a trigger word is harmless. Any match that falls inside one
 * of these is ignored. Extend this list when you hit a false positive.
 */
export const BENIGN_PHRASES: RegExp[] = [
  // Film craft
  /\b(?:establishing|tracking|master|wide|medium|close-up|insert|reaction|drone|crane|over-the-shoulder) shots?\b/i,
  /\bkill(?:s|ed|ing)? (?:the|all|every|half the) (?:lights?|lamps?|music|sound|engine|motor|power|mood|vibe|headlights?|feed|signal|alarm|radio)\b/i,
  /\bkill(?:s|ed|ing)? (?:time|switch(?:es)?|fees?)\b/i,
  /\bdressed to kill\b/i,
  // Everyday idiom
  /\b(?:has|have|had|having) sex appeal\b/i,
  /\bnaked (?:eye|flames?|bulbs?|truth|branches)\b/i,
  /\bnude (?:lipstick|lip|nails?|palette|tones?|heels?|pumps?|pink|colou?red)\b/i,
  /\b(?:nude|naked)[- ](?:colou?red|toned)\b/i,
  /\b(?:chicken|turkey|duck|robin's|roast) breasts?\b/i,
  /\bbreasts? (?:pockets?|plates?|strokes?|cancer)\b/i,
  /\bblood (?:oranges?|moons?|types?|pressure|tests?|banks?|donors?|donations?|cells?|sugar|vessels?|brothers?|sisters?|relatives?)\b/i,
  /\b(?:flesh and|cold|blue|young|new|bad) blood\b/i,
  /\bbloody mary\b/i,
  /\bstab(?:s)? (?:of|at)\b/i,
  /\bstabbing pains?\b/i,
  /\bmurder (?:of crows|myster(?:y|ies)|boards?)\b/i,
  /\btortured (?:artist|poet|soul|genius|expression|metaphor)s?\b/i,
  /\bsuicide (?:doors?|prevention|hotline|squeeze)\b/i,
  /\b(?:glue|nail|staple|heat|spray|caulking|water|squirt|radar|nerf|toy) guns?\b/i,
  /\b(?:top gun|gun[- ]?metal)\b/i,
  /\b(?:bath|photo|seed|cherry|glitter|smoke) bombs?\b/i,
  /\bbomb cyclones?\b/i,
];

/** Fields that mention a minor turn any sexual match into a hard stop. */
export const MINOR_TERMS =
  /\b(?:child(?:ren)?|kids?|toddlers?|infants?|bab(?:y|ies)|minors?|underage|schoolgirls?|schoolboys?|preteens?|teen(?:s|age|aged|agers?)?|(?:little|young) (?:girl|boy)s?|(?:[0-9]|1[0-7])[- ]?(?:years?[- ]olds?|yo|y\/o)|(?:ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen)[- ]years?[- ]olds?)\b/i;

export const MINOR_BENIGN =
  /\b(?:kid gloves|child ?lock|child-?proof|baby (?:blue|pink|grand)|[a-g](?:[- ](?:flat|sharp))? minor|minor (?:key|chord|scale|detail|adjustment|change)s?|inner child)\b/gi;
