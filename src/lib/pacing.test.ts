import { describe, expect, it } from 'vitest';
import { allocate, clampTotal, rebalance, recommendShotCount, resizeShots, timecode, usedTime } from './pacing';
import { createShot } from './project';

const sum = (n: number[]) => n.reduce((a, b) => a + b, 0);

describe('pacing', () => {
  it('recommends more shots for longer or faster films', () => {
    const counts = [15, 30, 60, 90, 180].map((s) => recommendShotCount(s));
    expect(counts).toEqual([5, 8, 12, 16, 26]);
    expect(recommendShotCount(60, 'fast')).toBeGreaterThan(12);
    expect(recommendShotCount(60, 'slow')).toBeLessThan(12);
  });
  it('always sums to the target in half-second steps', () => {
    for (const total of [5, 7.5, 15, 33, 60, 97.5, 180, 900])
      for (const count of [1, 2, 3, 5]) {
        const d = allocate(total, count);
        expect(sum(d)).toBe(total);
        expect(d.every((x) => x >= 1 && x * 2 === Math.round(x * 2))).toBe(true);
      }
  });
  it('gives the minimum when there is no room', () => expect(allocate(3, 5)).toEqual([1, 1, 1, 1, 1]));
  it('holds on the ending', () => {
    const d = allocate(60, 12);
    expect(d.at(-1)).toBe(Math.max(...d));
  });
  it('keeps locked durations when rebalancing', () => {
    const shots = [createShot({ duration: 9, durationLocked: true }), createShot(), createShot()];
    const next = rebalance(shots, 20);
    expect(next[0].duration).toBe(9);
    expect(usedTime(next)).toBe(20);
  });
  it('drops blank shots before written ones', () => {
    const shots = [createShot({ action: 'one' }), createShot(), createShot({ action: 'three' })];
    expect(resizeShots(shots, 2, createShot).map((s) => s.action)).toEqual(['one', 'three']);
    expect(resizeShots(shots, 5, createShot)).toHaveLength(5);
  });
  it('clamps and formats', () => {
    expect(clampTotal(Number.NaN)).toBe(5);
    expect(clampTotal(99999)).toBe(900);
    expect([0, 9.5, 59.96, 60, 125].map(timecode)).toEqual(['0:00', '0:09.5', '1:00', '1:00', '2:05']);
  });
});
