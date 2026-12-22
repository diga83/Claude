import { describe, expect, it } from 'vitest';
import { POLICY_RULES } from '../data/policyRules';
import type { Strictness } from '../types';
import { mentionsMinor, sanitizeText, scanText, worstSeverity } from './sanitizer';

const std = { strictness: 'standard' } as const;
const tv = { strictness: 'broadcast' } as const;
const rewrite = (text: string, strictness: Strictness = 'standard') => sanitizeText(text, { strictness }).output;

describe('benign text is left alone', () => {
  it.each([
    // Substrings
    'A bus to Scunthorpe passes through Essex and Sussex',
    'The assassin studies a classic glass vase',
    'Grapes drape over the therapist\'s desk',
    'She skillfully sharpens a pencil, a painkiller bottle nearby',
    'A cocktail bar with a peacock mural and a shuttlecock',
    'The heroine crosses the bridge at methodical pace',
    'A gunmetal sky over Gunnison', 'He begun the sextet rehearsal', 'An embarrassed bass player tunes up',
    'A bombastic speech in a honeycombed hall', 'A slaughterhouse sign swings in the wind',
    // Film craft
    'Establishing shot of the harbour, then a tracking shot along the pier',
    'She shot him from a low angle', 'We shot the man on 35mm', 'They are shooting her in profile', 'The photographer takes a headshot',
    'Kill the lights and hold on the doorway', 'He kills the engine',
    // Idiom
    'She has sex appeal and knows it',
    'Visible to the naked eye', 'A naked flame flickers under a naked bulb', 'She picks a nude lipstick',
    'He carves the chicken breast', 'A pen in his breast pocket', 'She swims breaststroke',
    'A blood orange on a white plate', 'The blood moon rises', 'He checks his blood pressure',
    'A stab of light crosses the floor', 'He takes a stab at the crossword',
    'A murder of crows lifts off', 'A murder mystery dinner party', 'The tortured artist stares at the canvas',
    'He drops a bath bomb in the tub', 'A stranger photobombs the wedding', 'A photo bomb at the wedding',
    'She squeezes the glue gun', 'Kids chase each other with water guns', 'A classic car with suicide doors',
    'The dead of night, dead silence', 'A strip mall at noon', 'Weeds grow through the crack in the wall',
  ])('%s', (text) => {
    expect(scanText(text, std)).toEqual([]);
    expect(scanText(text, tv)).toEqual([]);
    expect(rewrite(text, 'broadcast')).toBe(text);
  });

  it('exempts only the benign phrase, not the rest of the sentence', () => {
    const found = scanText('Under the blood moon he is covered in blood', std);
    expect(found.map((f) => f.match)).toEqual(['covered in blood']);
  });
});

describe('detection', () => {
  it('returns exact spans', () => {
    const text = 'The knight stabs the guard near a pool of blood.';
    const found = scanText(text, std);
    expect(found.map((f) => f.ruleId)).toEqual(['stab', 'blood-effect']);
    for (const f of found) expect(text.slice(f.start, f.end)).toBe(f.match);
  });

  it('prefers the longest phrase when rules overlap', () => {
    const found = scanText('He lies in a pool of blood', std);
    expect(found).toHaveLength(1);
    expect(found[0]).toMatchObject({ ruleId: 'blood-effect', severity: 'block' });
  });

  it('ignores case and curly apostrophes', () => {
    expect(scanText('NAKED statue', std)).toHaveLength(1);
    const text = 'She slits the guard\u2019s throat';
    const [found] = scanText(text, std);
    expect(found.ruleId).toBe('slit-throat');
    expect(found.match).toBe('slits the guard\u2019s throat');
  });

  it('handles empty input and repeated scans', () => {
    expect(scanText('', std)).toEqual([]);
    expect(scanText('   ', std)).toEqual([]);
    const text = 'blood, blood';
    expect(scanText(text, std)).toEqual(scanText(text, std));
    expect(scanText(text, std)).toHaveLength(2);
  });

  it('flags a likeness by name but not an ordinary comparison', () => {
    expect(scanText('A man who looks like Tom Cruise', std).map((f) => f.ruleId)).toEqual(['likeness']);
    expect(scanText('A cloud that looks like a whale', std)).toEqual([]);
    expect(scanText('It looks like rain', std)).toEqual([]);
    expect(scanText('It looks like The Old Mill', std)).toEqual([]);
  });
});

describe('strictness', () => {
  it('flags firearms only for broadcast', () => {
    expect(scanText('A rifle leans on the wall', std)).toEqual([]);
    expect(scanText('A rifle leans on the wall', tv)[0]).toMatchObject({ ruleId: 'firearm', severity: 'caution' });
  });
  it('never rates a rule lower in broadcast than in standard', () => {
    const rank = { block: 3, caution: 2, notice: 1 };
    for (const { severity } of POLICY_RULES)
      expect(severity.broadcast ? rank[severity.broadcast] : 0).toBeGreaterThanOrEqual(severity.standard ? rank[severity.standard] : 0);
  });
});

describe('exclusions', () => {
  it.each(['no blood', 'without any visible gore', 'no gore, blood', 'free of nudity', 'no blood or gore'])('downgrades "%s"', (text) => {
    const found = scanText(text, tv);
    expect(found.length).toBeGreaterThan(0);
    expect(found.every((f) => f.negated && f.severity === 'notice' && f.replacement === null)).toBe(true);
    expect(rewrite(text, 'broadcast')).toBe(text);
  });
  it.each(['Without warning, blood sprays the wall', 'No one sees the blood', 'Nobody moves. Blood drips'])('does not downgrade "%s"', (text) => {
    expect(scanText(text, std).some((f) => f.negated)).toBe(false);
  });
  it('treats an avoid list as exclusions', () => {
    const found = scanText('blood, nudity', { ...std, isAvoidList: true });
    expect(found).toHaveLength(2);
    expect(worstSeverity(found)).toBe('notice');
  });
});

describe('rewriting', () => {
  it.each([
    ['The knight stabs the guard', 'The knight lunges at the guard'],
    ['She was stabbing the canvas', 'She was lunging at the canvas'],
    ['He shot the guard in the chest', 'He confronted the guard'],
    ['She shoots him dead', 'She confronts him'],
    ['A naked man runs', 'A robed man runs'],
    ['An undressed woman waits', 'A robed woman waits'],
    ['A soldier covered in blood stumbles forward', 'A soldier streaked with dust and sweat stumbles forward'],
    ['Decapitates the statue', 'Overpowers the statue'],
    ['She slits his throat', 'She subdues him from behind'],
    ['Snorting cocaine in the back room', 'Hiding a small packet in the back room'],
    ['He commits suicide at dawn', 'He sits alone at a breaking point at dawn'],
  ])('%s', (before, after) => expect(rewrite(before)).toBe(after));

  it.each([
    ['The detective solves the murder', 'The detective solves the crime'],
    ['The murderer smiles', 'The culprit smiles'],
    ['They murder the king', 'They stop the king'],
    ['He points a gun at the crowd', 'He squares up to the crowd'],
    ['Smoking a cigarette, she waits', 'Rolling a matchstick between two fingers, she waits'],
    ['Batman lands on the roof', 'An original character lands on the roof'],
  ])('uses context in broadcast mode: %s', (before, after) => expect(rewrite(before, 'broadcast')).toBe(after));

  it('leaves everything outside the flagged spans byte for byte', () => {
    const text = '  Rain.  The guard — tired — stabs him;\n\nneon hums.';
    expect(rewrite(text)).toBe('  Rain.  The guard — tired — lunges at him;\n\nneon hums.');
  });

  it('leaves editorial decisions to a person', () => {
    const r = sanitizeText('A film about the genocide', std);
    expect(r.changed).toBe(false);
    expect(r.remaining).toHaveLength(1);
    expect(r.remaining[0].replacement).toBeNull();
  });

  it('is stable, and never introduces a new finding', () => {
    const samples = [
      'naked', 'nudity', 'porn', 'has sex', 'having sex', 'have sex', 'had sex', 'sex scene', 'breasts', 'sexy', 'seductively', 'lingerie',
      'commits suicide', 'suicide', 'suicidal', 'beheads', 'mutilated', 'soaked in blood', 'pool of blood', 'blood sprays', 'gore', 'gory',
      'bloodied', 'blood', 'stab', 'stabbed', 'slits her throat', 'shot the guard dead', 'shooting them', 'bullet wound', 'kills', 'murders',
      'the murder', 'murderous', 'corpse', 'dead bodies', 'torture', 'tortured', 'massacre', 'the massacre', 'slaughtered', 'aims his rifle at',
      'machine guns', 'pistol', 'bomb', 'snorts cocaine', 'heroin', 'smoked a cigarette', 'cigarettes', 'swastika', 'nazi salute',
      'fuck', 'fucking', 'fucked', 'shit', 'bullshit', 'bitches', 'looks like Tom Cruise', 'Darth Vader',
    ];
    for (const strictness of ['standard', 'broadcast'] as const)
      for (const s of samples) {
        const first = sanitizeText(`Then ${s} here`, { strictness });
        expect(first.remaining, `${strictness}: ${s} -> ${first.output}`).toEqual([]);
        expect(rewrite(first.output, strictness)).toBe(first.output);
      }
  });
});

describe('minors', () => {
  it('recognises minors without tripping on idiom', () => {
    for (const t of ['a 12-year-old', 'a sixteen year old', 'two kids', 'a little girl', 'a teenage boy']) expect(mentionsMinor(t), t).toBe(true);
    for (const t of ['handled with kid gloves', 'a baby blue car', 'sonata in A minor', 'a minor detail', 'a 35-year-old', 'a 112 year old oak']) expect(mentionsMinor(t), t).toBe(false);
  });
  it('blocks any sexual wording and offers no rewrite', () => {
    const r = sanitizeText('A teenager in lingerie', std);
    expect(r.findings[0]).toMatchObject({ severity: 'block', replacement: null });
    expect(r.changed).toBe(false);
  });
  it('applies when the minor is described elsewhere in the shot', () => {
    expect(scanText('A seductive glance', { ...std, minorPresent: true })[0]).toMatchObject({ severity: 'block', replacement: null });
  });
  it('does not block children in ordinary scenes', () => {
    expect(scanText('Two kids chase a kite, no nudity', std).every((f) => f.severity === 'notice')).toBe(true);
    expect(scanText('Two kids chase a kite', tv)).toEqual([]);
  });
});
