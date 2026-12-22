import { Clock3, LayoutGrid, Lightbulb, ShieldCheck, UsersRound, type LucideIcon } from 'lucide-react';
import { useEffect, useMemo, useState } from 'react';
import { lintShot } from '../lib/linter';
import { isBlank } from '../lib/project';
import { reviewProject } from '../lib/review';
import { BibleView } from './BibleView';
import { ExportDrawer } from './ExportDrawer';
import { useView, type View } from './hooks';
import { IdeasView, type IdeasState, initialIdeas } from './IdeasView';
import { PacingView } from './PacingView';
import { SafetyView } from './SafetyView';
import { SettingsDialog } from './SettingsDialog';
import { useStore } from './store';
import { StoryboardView } from './StoryboardView';
import { Toast } from './Toast';
import { TopBar } from './TopBar';
import { Badge, type Tint } from './ui';

const NAV: { view: View; label: string; icon: LucideIcon }[] = [
  { view: 'ideas', label: 'Ideas', icon: Lightbulb },
  { view: 'pacing', label: 'Pacing', icon: Clock3 },
  { view: 'bible', label: 'Bible', icon: UsersRound },
  { view: 'storyboard', label: 'Storyboard', icon: LayoutGrid },
  { view: 'safety', label: 'Safety', icon: ShieldCheck },
];

export function App() {
  const { project, undo } = useStore();
  const [view, go] = useView();
  const [panel, setPanel] = useState<'export' | 'settings' | null>(null);
  const [ideas, setIdeas] = useState<IdeasState>(() => initialIdeas(project));

  const reviews = useMemo(() => reviewProject(project), [project]);
  const shotsToFix = useMemo(() => project.shots.filter((s) => lintShot(s, project).some((i) => i.severity === 'error')), [project]);
  // Blank shots are unfinished, not wrong: they count at export but not in the nav.
  const writtenToFix = shotsToFix.filter((s) => !isBlank(s)).length;
  const flags = reviews.flatMap((r) => r.fields.flatMap((f) => f.result.findings));
  const blocks = flags.filter((f) => f.severity === 'block').length;
  const cautions = flags.filter((f) => f.severity === 'caution').length;

  // On narrow screens the nav scrolls sideways; keep the current page in sight.
  useEffect(() => {
    document.querySelector('nav [aria-current=page]')?.scrollIntoView({ block: 'nearest', inline: 'center' });
  }, [view]);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const typing = (e.target as HTMLElement).closest?.('input, textarea, select, dialog');
      if ((e.metaKey || e.ctrlKey) && !e.shiftKey && e.key.toLowerCase() === 'z' && !typing) {
        e.preventDefault();
        undo();
      }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [undo]);

  const badges: Partial<Record<View, { tint: Tint; count: number; label: string }>> = {
    storyboard: writtenToFix ? { tint: 'stop', count: writtenToFix, label: 'shots with errors' } : undefined,
    safety: blocks || cautions ? { tint: blocks ? 'stop' : 'warm', count: blocks + cautions, label: 'flagged terms' } : undefined,
  };

  return (
    <div className="flex min-h-dvh flex-col">
      <TopBar onExport={() => setPanel('export')} onSettings={() => setPanel('settings')} />
      <div className="flex flex-1 flex-col lg:flex-row">
        <nav aria-label="Workspace" className="sticky top-14 z-20 flex shrink-0 gap-1 overflow-x-auto border-b border-line bg-panel p-2 lg:h-[calc(100dvh-3.5rem)] lg:w-48 lg:flex-col lg:border-r lg:border-b-0 lg:p-3">
          {NAV.map(({ view: v, label, icon: Icon }) => {
            const badge = badges[v];
            return (
              <a
                key={v} href={`#${v}`} aria-current={v === view ? 'page' : undefined}
                className={`flex min-h-10 shrink-0 items-center gap-2.5 rounded-md px-3 text-sm transition-colors ${v === view ? 'bg-key-dim font-semibold text-key' : 'text-soft hover:bg-raised hover:text-ink'}`}
              >
                <Icon size={17} aria-hidden />
                {label}
                {badge && <span className="lg:ml-auto"><Badge tint={badge.tint}>{badge.count}<span className="sr-only"> {badge.label}</span></Badge></span>}
              </a>
            );
          })}
        </nav>
        <main className="min-w-0 flex-1 p-4 sm:p-6 lg:p-8">
          {view === 'ideas' && <IdeasView state={ideas} setState={setIdeas} go={go} />}
          {view === 'pacing' && <PacingView go={go} />}
          {view === 'bible' && <BibleView />}
          {view === 'storyboard' && <StoryboardView go={go} />}
          {view === 'safety' && <SafetyView reviews={reviews} go={go} />}
        </main>
      </div>
      {panel === 'export' && <ExportDrawer blocks={blocks} lintErrors={shotsToFix.length} onClose={() => setPanel(null)} go={(v) => { setPanel(null); go(v); }} />}
      {panel === 'settings' && <SettingsDialog onClose={() => setPanel(null)} />}
      <Toast key={panel ?? 'page'} />
    </div>
  );
}
