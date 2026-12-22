import { MAX_TOTAL, MIN_TOTAL } from '../data/options';
import type { Pace, Shot } from '../types';

export const STEP = 0.5;
export const MIN_SHOT = 1;

/** Average shot length by runtime: short pieces cut faster than long ones. */
const ASL_CURVE: [seconds: number, average: number][] = [
  [5, 2.5], [15, 3], [30, 3.75], [60, 5], [90, 5.6], [180, 7], [900, 9],
];
const PACE_FACTOR: Record<Pace, number> = { slow: 1.4, measured: 1, fast: 0.7 };

export const roundToStep = (seconds: number): number => Math.round(seconds / STEP) * STEP;

export function clampTotal(seconds: number): number {
  if (!Number.isFinite(seconds)) return MIN_TOTAL;
  return Math.min(MAX_TOTAL, Math.max(MIN_TOTAL, roundToStep(seconds)));
}

export const maxShotCount = (total: number): number => Math.max(1, Math.floor(total / MIN_SHOT));

export function clampCount(count: number, total: number): number {
  if (!Number.isFinite(count)) return 1;
  return Math.min(maxShotCount(total), Math.max(1, Math.round(count)));
}

export function averageShotLength(total: number, pace: Pace): number {
  const first = ASL_CURVE[0];
  const last = ASL_CURVE[ASL_CURVE.length - 1];
  let average = total <= first[0] ? first[1] : last[1];
  for (let i = 1; i < ASL_CURVE.length; i++) {
    const [x0, y0] = ASL_CURVE[i - 1];
    const [x1, y1] = ASL_CURVE[i];
    if (total >= x0 && total <= x1) average = y0 + ((total - x0) / (x1 - x0)) * (y1 - y0);
  }
  return average * PACE_FACTOR[pace];
}

export const recommendShotCount = (total: number, pace: Pace = 'measured'): number =>
  clampCount(total / averageShotLength(total, pace), total);

/**
 * Relative screen time at position 0..1. The opener and the final beat hold;
 * cutting accelerates into the climax at roughly three quarters in.
 */
function weightAt(index: number, count: number): number {
  if (count < 3) return 1;
  if (index === 0) return 1.2;
  if (index === count - 1) return 1.5;
  const position = index / (count - 1);
  return 1.1 - 0.4 * Math.max(0, 1 - Math.abs(position - 0.75) / 0.5);
}

/**
 * Splits `total` across `count` shots in 0.5s steps. The result always sums to
 * `total` exactly, unless there isn't room to give every shot MIN_SHOT.
 */
export function allocate(total: number, count: number, weights?: number[]): number[] {
  if (count <= 0) return [];
  const w = weights ?? Array.from({ length: count }, (_, i) => weightAt(i, count));
  const minUnits = MIN_SHOT / STEP;
  const spare = Math.round(total / STEP) - minUnits * count;
  if (spare <= 0) return Array(count).fill(MIN_SHOT);

  // Largest-remainder rounding on the ideal split, respecting the minimum.
  const weightSum = w.reduce((a, b) => a + b, 0);
  const ideal = w.map((x) => Math.max(0, (x / weightSum) * (spare + minUnits * count) - minUnits));
  const idealSum = ideal.reduce((a, b) => a + b, 0) || 1;
  const scaled = ideal.map((x) => (x / idealSum) * spare);
  const units = scaled.map(Math.floor);
  const leftover = spare - units.reduce((a, b) => a + b, 0);
  scaled
    .map((x, i) => ({ i, rest: x - Math.floor(x) }))
    .sort((a, b) => b.rest - a.rest || a.i - b.i)
    .slice(0, leftover)
    .forEach(({ i }) => units[i]++);
  return units.map((u) => (u + minUnits) * STEP);
}

/** Redistributes time across unlocked shots; locked durations never change. */
export function rebalance(shots: Shot[], total: number): Shot[] {
  const open = shots.map((s, i) => ({ s, i })).filter(({ s }) => !s.durationLocked);
  const locked = shots.reduce((sum, s) => sum + (s.durationLocked ? s.duration : 0), 0);
  const durations = allocate(Math.max(0, total - locked), open.length, open.map(({ i }) => weightAt(i, shots.length)));
  const byIndex = new Map(open.map(({ i }, k) => [i, durations[k]]));
  return shots.map((s, i) => (byIndex.has(i) ? { ...s, duration: byIndex.get(i)! } : s));
}

/** Grows or shrinks the list. Shrinking drops blank shots first, then from the end. */
export function resizeShots(shots: Shot[], count: number, makeShot: () => Shot): Shot[] {
  const next = [...shots];
  while (next.length < count) next.push(makeShot());
  while (next.length > count) {
    const blank = next.findLastIndex((s) => !s.action.trim() && !s.durationLocked);
    next.splice(blank === -1 ? next.length - 1 : blank, 1);
  }
  return next;
}

export const usedTime = (shots: Shot[]): number => shots.reduce((sum, s) => sum + s.duration, 0);

export const formatSeconds = (s: number): string => `${Number(s.toFixed(1))}s`;

/** m:ss.d, dropping the decimal when it is zero. */
export function timecode(seconds: number): string {
  const tenths = Math.round(seconds * 10);
  const m = Math.floor(tenths / 600);
  const rest = (tenths - m * 600) / 10;
  const [whole, decimal] = rest.toFixed(1).split('.');
  return `${m}:${whole.padStart(2, '0')}${decimal === '0' ? '' : `.${decimal}`}`;
}
