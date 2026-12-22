import { Plus, Sparkles } from 'lucide-react';
import { useMemo, useState } from 'react';
import { newId } from '../lib/id';
import { lintShot } from '../lib/linter';
import { allocate, recommendShotCount } from '../lib/pacing';
import { applyDrafts, createShot, isBlank, moveItem } from '../lib/project';
import { LockSwitch } from './BibleView';
import { useGenerator, type View } from './hooks';
import { ShotCard } from './ShotCard';
import { useStore } from './store';
import { Timeline } from './Timeline';
import { RemainingLabel } from './TopBar';
import { Button, Empty, ErrorNote, PageHeader } from './ui';

export function StoryboardView({ go }: { go: (v: View) => void }) {
  const { project, update } = useStore();
  const { busy, error, run, cancel } = useGenerator();
  const [dragged, setDragged] = useState<string | null>(null);
  const [over, setOver] = useState<string | null>(null);
  const { shots } = project;
  const blanks = shots.filter(isBlank).length;
  const hasStory = Boolean(project.logline.trim() || project.hook.trim());

  const flagged = useMemo(
    () => new Set(shots.filter((s) => !isBlank(s) && lintShot(s, project).some((i) => i.severity === 'error')).map((s) => s.id)),
    [shots, project],
  );

  const draft = () => {
    const base = shots.length
      ? shots
      : allocate(project.totalDuration, project.shotCountOverride ?? recommendShotCount(project.totalDuration, project.pace)).map((duration) => createShot({ duration }));
    return run(
      (ai, signal) => ai.draftShots(project, base.map((s) => s.duration), signal),
      (drafts) =>
        update(
          (p) => {
            // The list may have changed while a remote model was writing, so match by id.
            const byId = new Map(base.map((s, i) => [s.id, drafts[i]]));
            const current = p.shots.length ? p.shots : base;
            return { ...p, shots: current.flatMap((s) => (byId.get(s.id) ? applyDrafts(p, [s], [byId.get(s.id)!]) : [s])) };
          },
          { notice: 'Shots drafted' },
        ),
    );
  };

  const move = (from: number, to: number) => update((p) => ({ ...p, shots: moveItem(p.shots, from, to) }));
  const addShot = () =>
    update((p) => {
      const last = p.shots.at(-1);
      return { ...p, shots: [...p.shots, createShot({ locationId: last?.locationId ?? null })] };
    });
  const drop = (targetId: string) => {
    const from = shots.findIndex((s) => s.id === dragged);
    const to = shots.findIndex((s) => s.id === targetId);
    if (from >= 0 && to >= 0) move(from, to);
    setDragged(null);
    setOver(null);
  };

  const draftButton = busy
    ? <Button onClick={cancel}>Cancel drafting</Button>
    : <Button look={shots.length ? 'plain' : 'primary'} icon={Sparkles} onClick={draft} disabled={!hasStory}>{shots.length ? `Draft ${blanks} blank ${blanks === 1 ? 'shot' : 'shots'}` : 'Draft from story'}</Button>;

  let start = 0;
  return (
    <>
      <PageHeader title="Storyboard" intro="One card per shot. Every prompt stands on its own, so copy them one at a time or all together.">
        <LockSwitch />
        {(blanks > 0 || busy) && hasStory && shots.length > 0 && draftButton}
        <Button icon={Plus} onClick={addShot}>Add shot</Button>
      </PageHeader>
      {error && <div className="mb-4"><ErrorNote>{error}</ErrorNote></div>}
      {busy && <p role="status" className="mb-4 text-soft">Drafting shots…</p>}

      {!shots.length ? (
        <Empty title="No shots yet">
          <p className="mb-4">{hasStory ? 'Draft a full shot list from your story, or add shots by hand.' : 'Start with a story on the Ideas page, or add shots by hand.'}</p>
          <div className="flex flex-wrap gap-2">
            {hasStory ? draftButton : <Button look="primary" onClick={() => go('ideas')}>Go to Ideas</Button>}
            <Button onClick={addShot}>Add a blank shot</Button>
          </div>
        </Empty>
      ) : (
        <>
          <div className="mb-6">
            <p className="tc mb-2 text-sm"><span className="font-semibold">{shots.length} {shots.length === 1 ? 'shot' : 'shots'}</span> <RemainingLabel left={project.totalDuration - shots.reduce((t, s) => t + s.duration, 0)} /></p>
            <Timeline project={project} flagged={flagged} onSelect={(id) => document.getElementById(`shot-${id}`)?.scrollIntoView({ behavior: 'smooth', block: 'start' })} />
          </div>
          <ol className="grid items-start gap-5 min-[1360px]:grid-cols-2">
            {shots.map((s, i) => {
              const from = start;
              start += s.duration;
              const draggedIndex = shots.findIndex((x) => x.id === dragged);
              return (
                <li
                  key={s.id} className={`min-w-0 transition-opacity ${dragged === s.id ? 'opacity-40' : ''}`}
                  onDragOver={(e) => { if (dragged) { e.preventDefault(); setOver(s.id); } }}
                  onDrop={(e) => { if (dragged) { e.preventDefault(); drop(s.id); } }}
                >
                  <ShotCard
                    shot={s} index={i} start={from} isLast={i === shots.length - 1}
                    dropSide={over === s.id && dragged && dragged !== s.id ? (draggedIndex < i ? 'after' : 'before') : null}
                    onMove={(to) => move(i, to)}
                    onDuplicate={() => update((p) => ({ ...p, shots: p.shots.toSpliced(i + 1, 0, { ...s, id: newId() }) }))}
                    onDelete={() => update((p) => ({ ...p, shots: p.shots.filter((x) => x.id !== s.id) }), { notice: `Deleted shot ${i + 1}` })}
                    onDragStart={() => setDragged(s.id)}
                    onDragEnd={() => { setDragged(null); setOver(null); }}
                  />
                </li>
              );
            })}
          </ol>
          <Button className="mt-5" icon={Plus} onClick={addShot}>Add shot</Button>
        </>
      )}
    </>
  );
}
