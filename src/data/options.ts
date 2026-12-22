import type { AspectRatio, Pace, ShotSize, Strictness } from '../types';

export const GENRES = [
  'Thriller', 'Sci-Fi', 'Horror', 'Drama', 'Comedy', 'Romance', 'Action', 'Documentary',
] as const;

export const TONES = ['Tense', 'Melancholic', 'Playful', 'Epic', 'Intimate', 'Surreal', 'Gritty'] as const;

export const AUDIENCES = [
  'General audience', 'Young adults', 'Kids and family', 'Festival crowd', 'Social feed viewers',
] as const;

export const DURATION_PRESETS = [
  { seconds: 15, label: '15s' },
  { seconds: 30, label: '30s' },
  { seconds: 60, label: '60s' },
  { seconds: 90, label: '90s' },
  { seconds: 180, label: '3m' },
];
export const MIN_TOTAL = 5;
export const MAX_TOTAL = 900;

export const ASPECT_RATIOS: { value: AspectRatio; ratio: number; label: string }[] = [
  { value: '16:9', ratio: 16 / 9, label: 'Widescreen' },
  { value: '9:16', ratio: 9 / 16, label: 'Vertical' },
  { value: '2.39:1', ratio: 2.39, label: 'Anamorphic scope' },
];

export const PACES: { value: Pace; label: string }[] = [
  { value: 'slow', label: 'Slow' },
  { value: 'measured', label: 'Measured' },
  { value: 'fast', label: 'Fast' },
];

export const STRICTNESS: { value: Strictness; label: string }[] = [
  { value: 'standard', label: 'Standard' },
  { value: 'broadcast', label: 'Broadcast Safe' },
];

export const SHOT_SIZES: { value: ShotSize; label: string }[] = [
  { value: 'ECU', label: 'Extreme close-up' },
  { value: 'CU', label: 'Close-up' },
  { value: 'MCU', label: 'Medium close-up' },
  { value: 'MS', label: 'Medium shot' },
  { value: 'WS', label: 'Wide shot' },
  { value: 'EWS', label: 'Extreme wide shot' },
];

export const MOVEMENTS = [
  'Static, locked off', 'Slow push in', 'Slow pull back', 'Pan left', 'Pan right', 'Tilt up', 'Tilt down',
  'Tracking alongside', 'Dolly in', 'Dolly out', 'Crane up', 'Orbit', 'Handheld, subtle drift', 'Whip pan',
];

export const LIGHTING = [
  'Soft window daylight', 'Golden hour backlight', 'Overcast, even and diffuse', 'Low-key with a single hard source',
  'High-key, bright and even', 'Moonlight with cool fill', 'Neon practicals at night', 'Candlelight, warm falloff',
];

export const LENSES = [
  '24mm, deep focus', '35mm, natural perspective', '50mm, shallow depth of field', '85mm portrait compression',
  '100mm macro', 'Anamorphic, oval bokeh', '16mm film grain', 'Vintage glass, soft halation',
];
