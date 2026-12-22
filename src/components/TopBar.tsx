import { FileUp, FilePlus2, Save, Share, SlidersHorizontal, Undo2 } from 'lucide-react';
import { useRef } from 'react';
import { PROVIDERS } from '../lib/ai';
import { fileSlug } from '../lib/exporters';
import { formatSeconds, timecode, usedTime } from '../lib/pacing';
import { createProject } from '../lib/project';
import { exportProject, importProject } from '../lib/storage';
import { download } from './hooks';
import { useStore } from './store';
import { Button, IconButton } from './ui';

export function TopBar({ onExport, onSettings }: { onExport: () => void; onSettings: () => void }) {
  const { project, saved, settings, canUndo, update, undo, notify } = useStore();
  const file = useRef<HTMLInputElement>(null);

  const load = async (f: File) => {
    try {
      const next = importProject(await f.text());
      update(() => next, { notice: `Opened "${next.title || 'Untitled film'}"` });
    } catch (e) {
      notify(e instanceof Error ? e.message : 'That file could not be opened.', 'stop');
    }
  };

  return (
    <header className="sticky top-0 z-30 flex h-14 items-center gap-2 border-b border-line bg-panel px-3 lg:px-4">
      <a href="#ideas" className="flex shrink-0 items-center gap-2 lg:w-44" aria-label="FrameForge Studio">
        <img src="./favicon.svg" alt="" className="size-7" />
        <span className="hidden text-sm leading-tight font-semibold [font-stretch:115%] lg:block">FrameForge Studio</span>
      </a>
      <input
        aria-label="Film title" value={project.title} placeholder="Untitled film"
        onChange={(e) => update((p) => ({ ...p, title: e.target.value }), { key: 'title' })}
        className="min-w-0 flex-1 rounded-md border border-transparent bg-transparent px-2 py-1.5 font-semibold placeholder:text-faint hover:border-line focus:border-key focus:outline-none"
      />
      <RuntimeMeter />
      {!saved && <span role="status" className="hidden text-xs text-warm sm:block">Not saved: browser storage is off. Use Save project file.</span>}
      <IconButton icon={Undo2} label="Undo" onClick={undo} disabled={!canUndo} />
      <IconButton icon={FilePlus2} label="New project" className="max-sm:hidden" onClick={() => update(() => createProject(), { notice: 'Started a new project' })} />
      <IconButton icon={FileUp} label="Open project file" onClick={() => file.current?.click()} />
      <IconButton icon={Save} label="Save project file" onClick={() => { download(`${fileSlug(project.title)}.frameforge.json`, exportProject(project), 'application/json'); notify('Project file saved'); }} />
      <Button look="quiet" icon={SlidersHorizontal} onClick={onSettings} aria-label="AI settings">
        <span className="hidden md:inline">AI: {PROVIDERS.find((p) => p.id === settings.provider)?.label}</span>
      </Button>
      <Button look="primary" icon={Share} onClick={onExport} aria-label="Export"><span className="hidden sm:inline">Export</span></Button>
      <input
        ref={file} type="file" accept=".json,application/json" className="hidden" aria-hidden tabIndex={-1}
        onChange={(e) => {
          const f = e.target.files?.[0];
          e.target.value = '';
          if (f) void load(f);
        }}
      />
    </header>
  );
}

function RuntimeMeter() {
  const { project } = useStore();
  if (!project.shots.length) return null;
  const used = usedTime(project.shots);
  const left = project.totalDuration - used;
  return (
    <a href="#pacing" className="tc hidden shrink-0 items-baseline gap-2 px-2 text-sm md:flex">
      <span><span className="font-semibold">{timecode(used)}</span> <span className="text-faint">/ {timecode(project.totalDuration)}</span></span>
      <RemainingLabel left={left} />
    </a>
  );
}

export const RemainingLabel = ({ left }: { left: number }) => (
  <span className={left === 0 ? 'text-good' : left > 0 ? 'text-warm' : 'text-stop'}>
    {left === 0 ? 'On time' : `${formatSeconds(Math.abs(left))} ${left > 0 ? 'left' : 'over'}`}
  </span>
);
