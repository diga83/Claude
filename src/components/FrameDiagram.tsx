import { ASPECT_RATIOS, SHOT_SIZES } from '../data/options';
import type { AspectRatio, ShotSize } from '../types';

/** Frame height in "heads" (a standing figure is 8) and the space above the head. */
const FRAMING: Record<ShotSize, { heads: number; top: number }> = {
  EWS: { heads: 38, top: 24 },
  WS: { heads: 10, top: 1.1 },
  MS: { heads: 4.6, top: 0.5 },
  MCU: { heads: 2.9, top: 0.3 },
  CU: { heads: 1.6, top: 0.18 },
  ECU: { heads: 0.62, top: -0.2 },
};

/** What the shot size means in this aspect ratio, drawn with a standing figure. */
export function FrameDiagram({ size, aspect }: { size: ShotSize; aspect: AspectRatio }) {
  const { heads, top } = FRAMING[size];
  const ratio = ASPECT_RATIOS.find((a) => a.value === aspect)!.ratio;
  const width = heads * ratio;
  const hair = heads / 300;
  return (
    <svg
      viewBox={`${-width / 2} ${-top} ${width} ${heads}`} role="img" aria-label={`${SHOT_SIZES.find((s) => s.value === size)?.label} framing`}
      style={{ aspectRatio: ratio, ...(ratio < 1 ? { height: 150 } : { width: '100%' }) }} className="block max-w-full rounded-sm bg-raised"
    >
      <rect x={-width / 2} y={7.9} width={width} height={heads} fill="var(--color-line)" />
      <g fill="#7b8087">
        <path d="M-.95 7.95 -.8 4.2 -1 1.9Q-1 1.35-.35 1.25L.35 1.25Q1 1.35 1 1.9L.8 4.2 .95 7.95 .3 7.95 0 4.6-.3 7.95Z" />
        <rect x={-0.2} y={0.85} width={0.4} height={0.5} />
        <ellipse cx={0} cy={0.5} rx={0.38} ry={0.5} fill="#a2a7ad" />
      </g>
      <g fill="var(--color-room)">
        <ellipse cx={-0.15} cy={0.47} rx={0.055} ry={0.03} />
        <ellipse cx={0.15} cy={0.47} rx={0.055} ry={0.03} />
        <rect x={-0.1} y={0.76} width={0.2} height={0.02} rx={0.01} />
      </g>
      <g stroke="var(--color-ink)" strokeOpacity={0.22} strokeWidth={hair * 1.5}>
        {[1, 2].map((n) => (
          <g key={n}>
            <line x1={-width / 2 + (width * n) / 3} x2={-width / 2 + (width * n) / 3} y1={-top} y2={heads - top} />
            <line x1={-width / 2} x2={width / 2} y1={-top + (heads * n) / 3} y2={-top + (heads * n) / 3} />
          </g>
        ))}
      </g>
    </svg>
  );
}
