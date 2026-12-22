import { ArrowDown, ArrowUp, ClipboardCopy, Copy, GripVertical, Trash2, WandSparkles } from 'lucide-react';
import { useMemo, useState } from 'react';
import { LENSES, LIGHTING, MAX_TOTAL, MOVEMENTS, SHOT_SIZES } from '../data/options';
import { lintShot, type LintSeverity } from '../lib/linter';
import { MIN_SHOT, STEP, timecode } from '../lib/pacing';
import { buildPrompt } from '../lib/promptBuilder';
import { applyRewrites, canRewrite, reviewShot } from '../lib/review';
import type { Shot } from '../types';
import { FrameDiagram } from './FrameDiagram';
import { useCopy } from './hooks';
import { FieldFindings } from './SafetyReview';
import { useStore } from './store';
import { AreaField, Badge, Button, Field, IconButton, NumberInput, SelectField, TextField, type Tint } from './ui';

const LINT: Record<LintSeverity, { label: string; tint: Tint }> = {
  error: { label: 'Fix', tint: 'stop' }, warning: { label: 'Check', tint: 'warm' }, tip: { label: 'Tip', tint: 'neutral' },
};

export interface ShotCardProps {
  shot: Shot;
  index: number;
  start: number;
  isLast: boolean;
  dropSide: 'before' | 'after' | null;
  onMove: (to: number) => void;
  onDuplicate: () => void;
  onDelete: () => void;
  onDragStart: () => void;
  onDragEnd: () => void;
}

export function ShotCard({ shot, index, start, isLast, dropSide, onMove, onDuplicate, onDelete, onDragStart, onDragEnd }: ShotCardProps) {
  const { project, update } = useStore();
  const copy = useCopy();
  const [compare, setCompare] = useState(false);
  const issues = useMemo(() => lintShot(shot, project), [shot, project]);
  const review = useMemo(() => reviewShot(shot, index, project), [shot, index, project]);
  const prompt = buildPrompt(shot, project);
  const n = index + 1;

  const patch = (p: Partial<Shot>, key?: string) =>
    update((pr) => ({ ...pr, shots: pr.shots.map((s) => (s.id === shot.id ? { ...s, ...p } : s)) }), { key: key && `${shot.id}.${key}` });
  const text = (key: 'action' | 'movement' | 'lighting' | 'lens' | 'audio' | 'avoid') => ({
    value: shot[key], onChange: (v: string) => patch({ [key]: v }, key),
  });

  return (
    <article
      id={`shot-${shot.id}`} aria-label={`Shot ${n}`}
      className={`relative flex scroll-mt-28 flex-col rounded-lg bg-panel lg:scroll-mt-20 ${dropSide === 'before' ? 'shadow-[-4px_0_0_var(--color-key)]' : dropSide === 'after' ? 'shadow-[4px_0_0_var(--color-key)]' : ''}`}
    >
      <header className="flex items-center gap-1 border-b border-line py-1.5 pr-2 pl-1.5">
        <span
          draggable aria-hidden title="Drag to reorder"
          onDragStart={(e) => {
            e.dataTransfer.effectAllowed = 'move';
            e.dataTransfer.setData('text/plain', shot.id);
            const card = e.currentTarget.closest('article');
            if (card) e.dataTransfer.setDragImage(card, 16, 16);
            onDragStart();
          }}
          onDragEnd={onDragEnd}
          className="grid size-9 cursor-grab place-items-center rounded-md text-faint hover:bg-raised hover:text-ink active:cursor-grabbing pointer-coarse:hidden"
        >
          <GripVertical size={17} />
        </span>
        <h2 className="tc font-semibold pointer-coarse:pl-3">Shot {n}</h2>
        <span className="tc ml-2 text-sm text-faint max-sm:hidden">{timecode(start)} to {timecode(start + shot.duration)}</span>
        <div className="ml-auto flex">
          <IconButton icon={ArrowUp} label={`Move shot ${n} earlier`} disabled={index === 0} onClick={() => onMove(index - 1)} />
          <IconButton icon={ArrowDown} label={`Move shot ${n} later`} disabled={isLast} onClick={() => onMove(index + 1)} />
          <IconButton icon={Copy} label={`Duplicate shot ${n}`} onClick={onDuplicate} />
          <IconButton icon={Trash2} label={`Delete shot ${n}`} className="hover:!text-stop" onClick={onDelete} />
        </div>
      </header>

      <div className="grid gap-4 p-4 sm:grid-cols-[11rem_1fr]">
        <div className="flex flex-col gap-3">
          <div className="w-44 max-w-full"><FrameDiagram size={shot.size} aspect={project.aspectRatio} /></div>
          <div className="flex flex-col gap-3">
            <SelectField label="Size" value={shot.size} onChange={(size) => patch({ size })} options={SHOT_SIZES.map((s) => ({ value: s.value, label: `${s.value}: ${s.label.toLowerCase()}` }))} />
            <Field label="Seconds">
              {(id) => <NumberInput id={id} value={shot.duration} min={MIN_SHOT} max={MAX_TOTAL} step={STEP} onCommit={(duration) => patch({ duration, durationLocked: true })} />}
            </Field>
          </div>
        </div>
        <div className="flex min-w-0 flex-col gap-3">
          <AreaField label="Action" rows={3} placeholder="One subject doing one thing" {...text('action')} />
          {project.characters.length > 0 && (
            <fieldset>
              <legend className="mb-1 text-sm text-soft">Characters</legend>
              <div className="flex flex-wrap gap-1.5">
                {project.characters.map((c) => {
                  const on = shot.characterIds.includes(c.id);
                  return (
                    <button
                      key={c.id} type="button" aria-pressed={on}
                      onClick={() => patch({ characterIds: on ? shot.characterIds.filter((x) => x !== c.id) : [...shot.characterIds, c.id] })}
                      className={`min-h-8 rounded-full px-3 text-sm ring-1 transition-colors pointer-coarse:min-h-11 ${on ? 'bg-key-dim text-key ring-key' : 'text-soft ring-edge hover:text-ink'}`}
                    >
                      {c.name || 'Unnamed'}
                    </button>
                  );
                })}
              </div>
            </fieldset>
          )}
          {project.locations.length > 0 && (
            <SelectField
              label="Location" value={shot.locationId ?? ''} onChange={(v) => patch({ locationId: v || null })}
              options={[{ value: '', label: 'None' }, ...project.locations.map((l) => ({ value: l.id, label: l.name || 'Unnamed' }))]}
            />
          )}
        </div>
        <div className="grid gap-3 sm:col-span-2 sm:grid-cols-2">
          <TextField label="Camera movement" suggestions={MOVEMENTS} {...text('movement')} />
          <TextField label="Lighting" suggestions={LIGHTING} {...text('lighting')} />
          <TextField label="Lens and style" suggestions={LENSES} {...text('lens')} />
          <TextField label="Audio and SFX" placeholder="low room tone" {...text('audio')} />
          <TextField className="sm:col-span-2" label="Avoid" placeholder="text overlays, extra fingers" {...text('avoid')} />
        </div>
      </div>

      {issues.length > 0 && (
        <section aria-label="Prompt Doctor" className="border-t border-line px-4 py-3">
          <h3 className="mb-2 text-sm font-semibold">Prompt Doctor</h3>
          <ul className="flex flex-col gap-2 text-sm">
            {issues.map((i, k) => (
              <li key={k} className="flex items-baseline gap-2">
                <Badge tint={LINT[i.severity].tint}>{LINT[i.severity].label}</Badge>
                <span className="min-w-0">{i.message} <span className="text-soft">{i.fix}</span></span>
              </li>
            ))}
          </ul>
        </section>
      )}

      {review.fields.length > 0 && (
        <section aria-label="Safety" className="border-t border-line px-4 py-3">
          <div className="mb-2 flex flex-wrap items-center gap-2">
            <h3 className="text-sm font-semibold">Safety</h3>
            {canRewrite(review) && (
              <div className="ml-auto flex gap-1">
                <Button look="quiet" aria-pressed={compare} onClick={() => setCompare(!compare)}>{compare ? 'Hide comparison' : 'Compare'}</Button>
                <Button icon={WandSparkles} onClick={() => update((p) => applyRewrites(p, [review]), { notice: `Rewrote shot ${n}` })}>Rewrite safe</Button>
              </div>
            )}
          </div>
          <div className="flex flex-col gap-3">{review.fields.map((f) => <FieldFindings key={f.key} field={f} compare={compare} />)}</div>
        </section>
      )}

      <footer className="flex items-start gap-2 border-t border-line p-3 pl-4">
        <details className="min-w-0 flex-1">
          <summary className="flex min-h-9 items-center text-sm text-soft hover:text-ink">Finished prompt</summary>
          <p className="py-2 text-sm">{prompt}</p>
        </details>
        <Button icon={ClipboardCopy} onClick={() => copy(prompt, `Shot ${n} copied`)}>Copy</Button>
      </footer>
    </article>
  );
}
