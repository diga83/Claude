import { afterEach, describe, expect, it, vi } from 'vitest';
import { GENRES, TONES } from '../data/options';
import type { IdeaInput, Project } from '../types';
import { mockConcepts, mockShots } from './ai/mock';
import { createOpenAIProvider } from './ai/openai';
import { extractJson } from './ai/prompts';
import { diffWords } from './diff';
import { fileSlug, renderExport, toStoryboard } from './exporters';
import { lintShot } from './linter';
import { allocate, usedTime } from './pacing';
import { applyDrafts, createCharacter, createLocation, createProject, createShot, promoteConcept, removeCharacter } from './project';
import { buildPrompt, characterAnchor } from './promptBuilder';
import { applyRewrites, reviewProject } from './review';
import { exportProject, importProject } from './storage';

const input: IdeaInput = { genre: 'Thriller', tone: 'Tense', audience: 'General audience', seed: '', count: 5, variation: 0 };
const mara = createCharacter({ name: 'Mara', anchors: 'silver-streaked hair, scar', wardrobe: 'olive jacket' });
const bank = createLocation({ name: 'Bank', anchors: 'green marble counter' });
const film = (patch: Partial<Project> = {}) =>
  createProject({
    title: 'Test: Film!', characters: [mara], locations: [bank],
    shots: [
      createShot({ duration: 3, action: 'Mara waits', characterIds: [mara.id], locationId: bank.id, avoid: 'text, blur' }),
      createShot({ duration: 4.5, action: 'Mara turns', characterIds: [mara.id] }),
    ],
    ...patch,
  });

describe('continuity', () => {
  it('injects the identical anchor text into every shot when locked', () => {
    const p = film();
    for (const s of p.shots) expect(buildPrompt(s, p)).toContain(characterAnchor(mara));
    expect(buildPrompt(p.shots[0], p)).toContain('green marble counter');
  });
  it('uses names only when unlocked', () => {
    const p = film({ lockPrompts: false });
    expect(buildPrompt(p.shots[0], p)).toContain('Featuring Mara.');
    expect(buildPrompt(p.shots[0], p)).not.toContain('silver-streaked');
  });
  it('removes references along with a character', () => {
    expect(removeCharacter(film(), mara.id).shots.every((s) => s.characterIds.length === 0)).toBe(true);
  });
});

describe('exports', () => {
  it('renders every mode', () => {
    const p = film();
    expect(renderExport(p, 'prose').split('\n\n')).toHaveLength(2);
    expect(renderExport(p, 'list')).toMatch(/^1\. \[MS, 3s\][\s\S]*\n2\. \[MS, 4\.5s\]/);
    expect(renderExport(p, 'markdown')).toContain('### Shot 2: Medium shot (0:03 to 0:07.5)');
    const json = JSON.parse(renderExport(p, 'json'));
    expect(json.shots[0]).toMatchObject({ number: 1, characters: ['Mara'], location: 'Bank', avoid: ['text', 'blur'] });
    expect(toStoryboard(p).actualDuration).toBe(usedTime(p.shots));
  });
  it('makes safe file names', () => {
    expect(fileSlug('Test: Film!')).toBe('test-film');
    expect(fileSlug('  ')).toBe('untitled-film');
  });
});

describe('project files', () => {
  it('round-trips', () => {
    const p = film();
    expect(importProject(exportProject(p))).toEqual(p);
  });
  it('rejects other files with a useful message', () => {
    expect(() => importProject('{nope')).toThrow('not valid JSON');
    expect(() => importProject('[]')).toThrow('not a FrameForge project');
    expect(() => importProject(renderExport(film(), 'json'))).toThrow('storyboard export');
  });
  it('repairs bad values, dangling references and duplicate ids', () => {
    const p = importProject(JSON.stringify({
      title: 7, totalDuration: 1e9, aspectRatio: '4:3', evil: true,
      shots: [{ id: 'a', duration: -4, size: 'XXL', characterIds: ['ghost'], locationId: 'ghost' }, { id: 'a' }, null],
    }));
    expect(p).toMatchObject({ title: '', totalDuration: 900, aspectRatio: '16:9' });
    expect(p).not.toHaveProperty('evil');
    expect(p.shots).toHaveLength(2);
    expect(p.shots[0]).toMatchObject({ duration: 1, size: 'MS', characterIds: [], locationId: null });
    expect(p.shots[0].id).not.toBe(p.shots[1].id);
  });
});

describe('project-wide review', () => {
  it('rewrites Bible cards and shots together, leaving exclusions alone', () => {
    const p = film({
      characters: [{ ...mara, wardrobe: 'blood-soaked coat' }],
      shots: [createShot({ action: 'Mara stabs the guard', avoid: 'gore' })],
    });
    const next = applyRewrites(p, reviewProject(p));
    expect(next.characters[0].wardrobe).toBe('battle-worn coat');
    expect(next.shots[0]).toMatchObject({ action: 'Mara lunges at the guard', avoid: 'gore' });
  });
  it('carries a minor on a Bible card into the shot, and the reverse', () => {
    const kid = createCharacter({ name: 'Sam', anchors: 'a 12-year-old' });
    const a = film({ characters: [kid], shots: [createShot({ action: 'A seductive look', characterIds: [kid.id] })] });
    expect(reviewProject(a)[0].fields[0].result.findings[0]).toMatchObject({ severity: 'block', replacement: null });
    const adult = createCharacter({ name: 'Ana', wardrobe: 'lingerie' });
    const b = film({ characters: [adult], shots: [createShot({ action: 'A schoolgirl waits', characterIds: [adult.id] })] });
    expect(reviewProject(b)[0].fields[0].result.findings[0]).toMatchObject({ severity: 'block', replacement: null });
  });
});

describe('offline generator', () => {
  it('is deterministic and varies by batch', () => {
    expect(mockConcepts(input)).toEqual(mockConcepts(input));
    expect(mockConcepts({ ...input, variation: 1 })).not.toEqual(mockConcepts(input));
  });
  it('returns 3 to 5 distinct concepts and uses the seed', () => {
    for (const count of [1, 3, 4, 5, 9]) {
      const c = mockConcepts({ ...input, count, seed: 'the Lighthouse' });
      expect(c).toHaveLength(Math.min(5, Math.max(3, count)));
      expect(new Set(c.map((x) => x.title)).size).toBe(c.length);
      expect(c.every((x) => /lighthouse/i.test(x.logline))).toBe(true);
    }
  });
  it('drafts storyboards that pass its own linter and the broadcast check', () => {
    for (const genre of GENRES)
      for (const tone of TONES)
        for (const concept of mockConcepts({ ...input, genre, tone })) {
          expect(JSON.stringify(concept)).not.toMatch(/[{}]\w+\}|undefined/);
          const p = promoteConcept(createProject({ strictness: 'broadcast' }), concept, { genre, tone, audience: '' });
          const shots = allocate(60, 12).map((duration) => createShot({ duration }));
          p.shots = applyDrafts(p, shots, mockShots(p, shots.map((s) => s.duration)));
          for (const [i, s] of p.shots.entries()) {
            const issues = lintShot(s, p).filter((x) => x.severity !== 'tip');
            expect(issues, `${genre}/${tone}/${concept.title} #${i + 1}: ${s.action} | ${s.lighting} | ${p.locations[0].lighting}`).toEqual([]);
          }
          const flagged = reviewProject(p).flatMap((r) => r.fields.flatMap((f) => f.result.findings.map((x) => `${f.text} -> ${x.match}`)));
          expect(flagged).toEqual([]);
        }
  });
  it('never overwrites a written shot', () => {
    const p = film({ shots: [createShot({ action: 'Keep me' }), createShot()] });
    const next = applyDrafts(p, p.shots, mockShots(p, [4, 4]));
    expect(next[0]).toBe(p.shots[0]);
    expect(next[1].action).not.toBe('');
  });
});

describe('remote provider plumbing', () => {
  afterEach(() => vi.unstubAllGlobals());

  it('finds JSON in messy replies', () => {
    expect(extractJson('{"a":1}')).toEqual({ a: 1 });
    expect(extractJson('Sure!\n```json\n{"a":1}\n```')).toEqual({ a: 1 });
    expect(extractJson('Here: [1,2] done')).toEqual([1, 2]);
    expect(() => extractJson('sorry')).toThrow('valid JSON');
  });
  it('retries without JSON mode, then parses the reply', async () => {
    const reply = { concepts: [{ title: 'T', logline: 'L' }, { title: '' }] };
    const fetch = vi.fn()
      .mockResolvedValueOnce(new Response('{}', { status: 400 }))
      .mockResolvedValueOnce(Response.json({ choices: [{ message: { content: JSON.stringify(reply) } }] }));
    vi.stubGlobal('fetch', fetch);
    const provider = createOpenAIProvider({ baseUrl: 'http://localhost:1/v1/', model: 'm', apiKey: '' });
    expect(await provider.generateConcepts(input)).toEqual([{ title: 'T', logline: 'L', hook: '', ending: '', motif: '' }]);
    expect(fetch.mock.calls[0][0]).toBe('http://localhost:1/v1/chat/completions');
    expect(JSON.parse(fetch.mock.calls[1][1].body)).not.toHaveProperty('response_format');
  });
  it('explains a rejected key', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response('', { status: 401 })));
    await expect(createOpenAIProvider({ baseUrl: 'http://x', model: 'm', apiKey: 'k' }).generateConcepts(input)).rejects.toThrow('key was rejected');
  });
});

describe('diff', () => {
  it('rebuilds both sides exactly', () => {
    const before = 'The knight stabs the guard.';
    const after = 'The knight lunges at the guard.';
    const parts = diffWords(before, after);
    expect(parts.filter((p) => p.type !== 'added').map((p) => p.text).join('')).toBe(before);
    expect(parts.filter((p) => p.type !== 'removed').map((p) => p.text).join('')).toBe(after);
  });
});
