import type { Project } from '../types';
import { formatSeconds, timecode, usedTime } from '../lib/pacing';

/** Shots drawn to scale against the target runtime. Hatching marks unfilled time. */
export function Timeline({ project, flagged, onSelect }: { project: Project; flagged?: Set<string>; onSelect: (id: string) => void }) {
  const used = usedTime(project.shots);
  const left = project.totalDuration - used;
  const scale = Math.max(used, project.totalDuration);
  return (
    <div>
      <ol className="relative flex h-12 w-full gap-px overflow-hidden rounded-md bg-room" aria-label="Timeline">
        {project.shots.map((s, i) => (
          <li key={s.id} style={{ width: `${(s.duration / scale) * 100}%` }} className="min-w-0">
            <button
              type="button" onClick={() => onSelect(s.id)}
              aria-label={`Shot ${i + 1}, ${formatSeconds(s.duration)}, ${s.size}${flagged?.has(s.id) ? ', needs attention' : ''}`}
              title={`Shot ${i + 1}: ${formatSeconds(s.duration)}`}
              className={`tc flex h-full w-full flex-col items-center justify-center overflow-hidden border-t-2 text-xs transition-colors focus-visible:outline-offset-[-2px] ${flagged?.has(s.id) ? 'border-stop bg-stop-dim hover:brightness-125' : s.action.trim() ? 'border-key bg-key-dim hover:brightness-125' : 'border-edge bg-raised hover:brightness-125'}`}
            >
              <span className="font-semibold">{i + 1}</span>
              <span className="text-soft max-md:hidden">{project.shots.length <= 16 && formatSeconds(s.duration)}</span>
            </button>
          </li>
        ))}
        {left > 0 && (
          <li aria-hidden style={{ width: `${(left / scale) * 100}%` }} className="bg-[repeating-linear-gradient(135deg,var(--color-line)_0_2px,transparent_2px_8px)]" />
        )}
        {left < 0 && (
          <li aria-hidden style={{ left: `${(project.totalDuration / scale) * 100}%` }} className="absolute inset-y-0 w-0.5 bg-ink" />
        )}
      </ol>
      <div className="tc mt-1 flex justify-between text-xs text-faint"><span>0:00</span><span>{timecode(scale)}</span></div>
    </div>
  );
}
