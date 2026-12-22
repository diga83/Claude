import { describe, expect, it } from 'vitest';
import type { Shot } from '../types';
import { countActionBeats, findCameraMoves, lintShot, type LintContext, type LintIssue } from './linter';
import { createCharacter, createLocation, createShot } from './project';

const empty: LintContext = { characters: [], locations: [], lockPrompts: true };
const lint = (patch: Partial<Shot>, ctx: LintContext = empty) => lintShot(createShot({ action: 'A fox waits', ...patch }), ctx);
const rules = (issues: LintIssue[]) => issues.map((i) => i.rule);

describe('subject', () => {
  it.each(['Walks down the hall', 'Running through the forest', 'Slowly opens the door', 'Turning', 'Waves at the camera'])('flags "%s"', (action) => {
    expect(rules(lint({ action }))).toContain('missing-subject');
  });
  it.each([
    'A fox crosses the road', 'Waves crash on the rocks', 'Running water fills the sink', 'Rain on glass', 'Two dancers turn',
    'Walking through the forest, a soldier stops', 'Morning light creeps over the bed', 'Her hand rests on the rail', 'King Lear enters',
  ])('accepts "%s"', (action) => {
    expect(rules(lint({ action }))).not.toContain('missing-subject');
    expect(rules(lint({ action }))).not.toContain('unanchored-pronoun');
  });
  it('flags a pronoun with nobody attached, and clears once a character is tagged', () => {
    const mara = createCharacter({ name: 'Mara' });
    const ctx = { ...empty, characters: [mara] };
    expect(rules(lint({ action: 'She opens the door' }, ctx))).toContain('unanchored-pronoun');
    expect(rules(lint({ action: 'She opens the door', characterIds: [mara.id] }, ctx))).toEqual([]);
    expect(rules(lint({ action: 'Mara opens the door' }, ctx))).toEqual([]);
  });
  it('does not accept a tag that points at a deleted character', () => {
    expect(rules(lint({ action: 'She waits', characterIds: ['gone'] }))).toContain('unanchored-pronoun');
  });
  it('copes with names containing regex characters', () => {
    expect(() => lint({ action: 'Runs away' }, { ...empty, characters: [createCharacter({ name: 'R2 (unit' })] })).not.toThrow();
  });
  it('reports an empty action once', () => expect(rules(lint({ action: '  ' }))).toEqual(['missing-action']));
});

describe('motion', () => {
  it('flags too much motion for a short clip', () => {
    const action = 'A thief jumps the fence, runs across the yard, climbs the wall and dives through a window';
    const issue = lint({ action, duration: 3 }).find((i) => i.rule === 'overloaded-motion');
    expect(issue?.severity).toBe('error');
    expect(rules(lint({ action, duration: 10 }))).not.toContain('overloaded-motion');
  });
  it('counts verbs, not nouns or held poses', () => {
    expect(countActionBeats('A runner finishes the run after a long walk')).toEqual([]);
    expect(countActionBeats('She stands, watches and smiles')).toEqual([]);
    expect(countActionBeats('He ran, running and running, then jumped')).toEqual(['run', 'jump']);
    expect(countActionBeats('She walks past parked cars')).toEqual(['walk']);
  });
  it('reads camera moves from the action only when it mentions the camera', () => {
    expect(rules(lint({ action: 'A chef lifts the frying pan', movement: 'Static, locked off' }))).toEqual([]);
    expect(rules(lint({ action: 'A chef waits. The camera pans left', movement: 'Static, locked off' }))).toContain('static-conflict');
  });
  it('does not mistake other words for camera moves', () => {
    expect(findCameraMoves('Panoramic view, tilted frame, company car')).toEqual([]);
  });
  it('flags stacked camera moves in a short clip', () => {
    expect(rules(lint({ movement: 'Pan left while craning up', duration: 4 }))).toContain('stacked-camera');
    expect(rules(lint({ movement: 'Slow push in', duration: 4 }))).toEqual([]);
  });
});

describe('lighting', () => {
  it.each(['Midday sun, moonlight on the wall', 'High-key and low-key', 'Harsh light, diffused'])('flags "%s"', (lighting) => {
    expect(rules(lint({ lighting }))).toContain('lighting-conflict');
  });
  it.each([
    'Warm key, cool fill', 'Soft key with a hard source as rim', 'Day-for-night, moonlight feel', 'Daylight-balanced lamp at night',
    'Neon practicals at night', 'Golden hour backlight, warm', 'Moonlight with cool fill',
  ])('accepts "%s"', (lighting) => expect(rules(lint({ lighting }))).not.toContain('lighting-conflict'));
  it('checks the location baseline only when anchors are locked in', () => {
    const place = createLocation({ name: 'Yard', lighting: 'moonlight' });
    const shot = { lighting: 'Midday sun', locationId: place.id };
    expect(rules(lint(shot, { ...empty, locations: [place] }))).toContain('lighting-conflict');
    expect(rules(lint(shot, { ...empty, locations: [place], lockPrompts: false }))).not.toContain('lighting-conflict');
  });
});

describe('other checks', () => {
  it('flags asking for what you avoid, on whole words only', () => {
    expect(rules(lint({ action: 'A fox waits in the rain', avoid: 'rain' }))).toContain('avoid-conflict');
    expect(rules(lint({ action: 'A train waits', avoid: 'rain' }))).not.toContain('avoid-conflict');
  });
  it('flags double negatives', () => expect(rules(lint({ avoid: 'no blur' }))).toContain('avoid-negation'));
  it('flags detail that the framing cannot show', () => {
    expect(rules(lint({ size: 'EWS', action: 'A tear rolls down the pilot\'s cheek' }))).toContain('framing-mismatch');
    expect(rules(lint({ size: 'ECU', action: 'A fox runs' }))).toContain('framing-mismatch');
  });
  it('flags dialogue that cannot fit', () => {
    const audio = '"One two three four five six seven eight nine ten eleven twelve"';
    expect(rules(lint({ audio, duration: 2 }))).toContain('dialogue-length');
    expect(rules(lint({ audio, duration: 6 }))).not.toContain('dialogue-length');
  });
  it('lists errors first', () => {
    const issues = lint({ action: 'Runs through an epic field', duration: 12 });
    expect(issues[0].severity).toBe('error');
    expect(issues.at(-1)?.severity).toBe('tip');
  });
});
