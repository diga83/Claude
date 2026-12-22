import { Lock, LockOpen, Minus, Plus } from 'lucide-react';
import { ASPECT_RATIOS, DURATION_PRESETS, MAX_TOTAL, MIN_TOTAL, PACES } from '../data/options';
import {
  allocate, clampCount, clampTotal, formatSeconds, maxShotCount, MIN_SHOT, rebalance, recommendShotCount, resizeShots, STEP, timecode, usedTime,
} from '../lib/pacing';
import { createShot } from '../lib/project';
import type { Project } from '../types';
import type { View } from './hooks';
import { useStore } from './store';
import { Timeline } from './Timeline';
import { RemainingLabel } from './TopBar';
import { Button, Field, IconButton, NumberInput, PageHeader, Segmented } from './ui';

export function PacingView({ go }: { go: (v: View) => void }) {
  const { project, update } = useStore();
  const { totalDuration: total, pace, shots } = project;
  const recommended = recommendShotCount(total, pace);
  const count = clampCount(project.shotCountOverride ?? recommended, total);
  const used = usedTime(shots);
  const left = total - used;
  const plan = allocate(total, count);
  const removed = shots.length - count;

  const set = (patch: Partial<Project>, key?: string) => update((p) => ({ ...p, ...patch }), { key });
  const setCount = (n: number) => set({ shotCountOverride: clampCount(n, total) }, 'count');
  const apply = () =>
    update((p) => ({ ...p, shots: rebalance(resizeShots(p.shots, count, createShot), p.totalDuration) }), {
      notice: removed > 0 ? `Timeline updated, ${removed} ${removed === 1 ? 'shot' : 'shots'} removed` : 'Timeline updated',
    });
  const setShot = (id: string, patch: { duration?: number; durationLocked?: boolean }) =>
    update((p) => ({ ...p, shots: p.shots.map((s) => (s.id === id ? { ...s, ...patch } : s)) }));

  let start = 0;
  return (
    <>
      <PageHeader title="Pacing" intro="Set the runtime and frame. Shot count and lengths follow, and you can override any of them." />
      <div className="grid gap-8 xl:grid-cols-[22rem_1fr]">
        <section aria-label="Format" className="flex h-fit flex-col gap-6 rounded-lg bg-panel p-5">
          <div className="flex flex-col gap-3">
            <Segmented
              label="Runtime" value={DURATION_PRESETS.some((p) => p.seconds === total) ? String(total) : null}
              onChange={(v) => set({ totalDuration: Number(v) })} options={DURATION_PRESETS.map((p) => ({ value: String(p.seconds), label: p.label }))}
            />
            <Field label="Custom runtime (seconds)">
              {(id) => <NumberInput id={id} value={total} min={MIN_TOTAL} max={MAX_TOTAL} step={STEP} onCommit={(n) => set({ totalDuration: clampTotal(n) })} className="!w-32" />}
            </Field>
          </div>

          <fieldset>
            <legend className="mb-1 text-sm text-soft">Aspect ratio</legend>
            <div className="grid grid-cols-3 gap-2">
              {ASPECT_RATIOS.map((a) => {
                const on = a.value === project.aspectRatio;
                return (
                  <button
                    key={a.value} type="button" aria-pressed={on} onClick={() => set({ aspectRatio: a.value })}
                    className={`flex flex-col items-center gap-1 rounded-md p-3 ring-1 transition-colors ${on ? 'bg-key-dim text-key ring-key' : 'bg-room text-soft ring-line hover:text-ink'}`}
                  >
                    <span className="grid h-10 place-items-center"><span className="block rounded-[2px] border-2 border-current" style={{ aspectRatio: a.ratio, ...(a.ratio < 1 ? { height: 38 } : { width: 48 }) }} /></span>
                    <span className="tc text-sm font-semibold">{a.value}</span>
                    <span className="text-center text-xs leading-tight">{a.label}</span>
                  </button>
                );
              })}
            </div>
          </fieldset>

          <Segmented label="Cutting pace" value={pace} onChange={(v) => set({ pace: v })} options={PACES} />

          <div>
            <Field label="Shots" hint={`${recommended} recommended, averaging ${formatSeconds(total / count)} each at ${count}.`}>
              {(id) => (
                <div className="flex items-center gap-1">
                  <IconButton icon={Minus} label="Fewer shots" disabled={count <= 1} onClick={() => setCount(count - 1)} />
                  <NumberInput id={id} value={count} min={1} max={maxShotCount(total)} onCommit={setCount} className="!w-20 text-center" />
                  <IconButton icon={Plus} label="More shots" disabled={count >= maxShotCount(total)} onClick={() => setCount(count + 1)} />
                  {project.shotCountOverride !== null && project.shotCountOverride !== recommended && (
                    <Button look="quiet" onClick={() => set({ shotCountOverride: null })}>Use {recommended}</Button>
                  )}
                </div>
              )}
            </Field>
          </div>

          <div className="flex flex-col gap-2">
            <Button look="primary" onClick={apply}>{shots.length ? `Rebalance to ${count} shots` : `Create ${count} shots`}</Button>
            {shots.length > 0 && (
              <p className="text-xs text-faint">
                {removed > 0 ? `Removes ${removed} ${removed === 1 ? 'shot' : 'shots'}, blank ones first. ` : ''}Locked durations stay as they are.
              </p>
            )}
          </div>
        </section>

        <section aria-label="Shot durations" className="min-w-0">
          {!shots.length ? (
            <>
              <h2 className="text-lg font-semibold">Suggested cut</h2>
              <p className="mb-4 text-soft">Long opener, faster cutting into the climax, and a hold on the ending.</p>
              <ol className="flex h-40 items-end gap-1" aria-label="Suggested shot lengths">
                {plan.map((d, i) => (
                  <li key={i} className="tc flex h-full min-w-0 flex-1 flex-col items-center justify-end gap-1 text-xs text-soft">
                    <span className={plan.length > 24 ? 'sr-only' : ''}>{formatSeconds(d)}</span>
                    <span aria-hidden className="w-full rounded-t-sm bg-key-dim ring-1 ring-key/40 ring-inset" style={{ height: `${(d / Math.max(...plan)) * 80}%` }} />
                  </li>
                ))}
              </ol>
            </>
          ) : (
            <>
              <div className="tc mb-4 flex flex-wrap items-baseline gap-x-4" role="status">
                <span className="text-4xl font-semibold">{timecode(used)}</span>
                <span className="text-xl text-faint">of {timecode(total)}</span>
                <span className="text-xl font-semibold"><RemainingLabel left={left} /></span>
              </div>
              <Timeline project={project} onSelect={(id) => document.getElementById(`dur-${id}`)?.focus()} />
              <ol className="mt-4 divide-y divide-line">
                {shots.map((s, i) => {
                  const from = start;
                  start += s.duration;
                  return (
                    <li key={s.id} className="flex items-center gap-3 py-2">
                      <span className="tc w-6 text-right font-semibold">{i + 1}</span>
                      <span className="tc w-24 text-sm text-faint max-sm:hidden">{timecode(from)} to {timecode(start)}</span>
                      <NumberInput id={`dur-${s.id}`} aria-label={`Shot ${i + 1} duration in seconds`} value={s.duration} min={MIN_SHOT} max={MAX_TOTAL} step={STEP}
                        onCommit={(duration) => setShot(s.id, { duration, durationLocked: true })} className="!w-20" />
                      <IconButton
                        icon={s.durationLocked ? Lock : LockOpen} aria-pressed={s.durationLocked} label={s.durationLocked ? `Unlock shot ${i + 1} duration` : `Lock shot ${i + 1} duration`}
                        className={s.durationLocked ? '!text-key' : ''} onClick={() => setShot(s.id, { durationLocked: !s.durationLocked })}
                      />
                      <span className="tc w-10 text-sm text-soft">{s.size}</span>
                      <span className={`min-w-0 flex-1 truncate text-sm ${s.action ? 'text-soft' : 'text-faint'}`}>{s.action || 'Not written yet'}</span>
                    </li>
                  );
                })}
              </ol>
              <Button className="mt-4" onClick={() => go('storyboard')}>Open the storyboard</Button>
            </>
          )}
        </section>
      </div>
    </>
  );
}
