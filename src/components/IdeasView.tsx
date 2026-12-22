import { Check, RefreshCw, Sparkles } from 'lucide-react';
import type { Dispatch, SetStateAction } from 'react';
import { AUDIENCES, GENRES, TONES } from '../data/options';
import { promoteConcept } from '../lib/project';
import type { Concept, IdeaInput, Project } from '../types';
import { useGenerator, type View } from './hooks';
import { useStore } from './store';
import { AreaField, Button, Empty, ErrorNote, Segmented, SelectField, TextField, PageHeader } from './ui';

export interface IdeasState {
  input: IdeaInput;
  concepts: Concept[];
  /** The inputs that produced `concepts`, which may differ from the form by now. */
  source: IdeaInput | null;
}

export const initialIdeas = (p: Project): IdeasState => ({
  input: { genre: p.genre, tone: p.tone, audience: p.audience, seed: '', count: 4, variation: 0 }, concepts: [], source: null,
});

const asOptions = (items: readonly string[], current: string) =>
  (items.includes(current) ? items : [current, ...items]).map((v) => ({ value: v, label: v }));

export function IdeasView({ state, setState, go }: { state: IdeasState; setState: Dispatch<SetStateAction<IdeasState>>; go: (v: View) => void }) {
  const { project, update } = useStore();
  const { busy, error, run, cancel } = useGenerator();
  const { input, concepts, source } = state;
  const set = (patch: Partial<IdeaInput>) => setState((s) => ({ ...s, input: { ...s.input, variation: 0, ...patch } }));

  const generate = (next: IdeaInput) =>
    run((ai, signal) => ai.generateConcepts(next, signal), (result) => setState({ input: next, concepts: result, source: next }));

  const promote = (c: Concept) =>
    update((p) => promoteConcept(p, c, source ?? input), {
      notice: project.shots.some((s) => s.action) ? `"${c.title}" is now your film. Your shots are unchanged.` : `"${c.title}" is now your film`,
    });
  const story = (patch: Partial<Project>, key: string) => update((p) => ({ ...p, ...patch }), { key });

  return (
    <>
      <PageHeader title="Ideas" intro="Pick a direction, compare a few concepts, and promote one into your project." />
      <div className="grid gap-8 xl:grid-cols-[20rem_1fr]">
        <form className="flex h-fit flex-col gap-4 rounded-lg bg-panel p-5" onSubmit={(e) => { e.preventDefault(); if (!busy) void generate({ ...input, variation: 0 }); }}>
          <SelectField label="Genre" value={input.genre} onChange={(genre) => set({ genre })} options={asOptions(GENRES, input.genre)} />
          <SelectField label="Tone" value={input.tone} onChange={(tone) => set({ tone })} options={asOptions(TONES, input.tone)} />
          <SelectField label="Audience" value={input.audience} onChange={(audience) => set({ audience })} options={asOptions(AUDIENCES, input.audience)} />
          <TextField label="Seed keyword (optional)" value={input.seed} onChange={(seed) => set({ seed })} placeholder="lighthouse" />
          <Segmented label="Concepts" value={String(input.count)} onChange={(n) => set({ count: Number(n) })} options={['3', '4', '5'].map((v) => ({ value: v, label: v }))} />
          {busy
            ? <Button onClick={cancel}>Cancel</Button>
            : <Button look="primary" type="submit" icon={Sparkles}>Generate concepts</Button>}
          {error && <ErrorNote>{error}</ErrorNote>}
        </form>

        <section aria-label="Concepts" aria-busy={busy} className="min-w-0">
          {!concepts.length && !busy && (
            <Empty title="No concepts yet">Choose a genre and tone, then generate. If you already have an idea, write it under Your story below.</Empty>
          )}
          {busy && <p role="status" className="mb-4 text-soft">Writing concepts…</p>}
          {concepts.length > 0 && (
            <>
              <div className={`grid gap-4 transition-opacity md:grid-cols-2 ${busy ? 'opacity-40' : ''}`}>
                {concepts.map((c) => {
                  const active = project.title === c.title && project.logline === c.logline;
                  return (
                    <article key={c.title + c.logline} className={`flex flex-col gap-3 rounded-lg bg-panel p-5 ring-1 ${active ? 'ring-key' : 'ring-transparent'}`}>
                      <h2 className="text-lg leading-snug font-semibold">{c.title}</h2>
                      <p>{c.logline}</p>
                      <dl className="flex flex-col gap-2 text-sm">
                        <div><dt className="text-faint">Hook</dt><dd className="text-soft">{c.hook}</dd></div>
                        <div><dt className="text-faint">Ending</dt><dd className="text-soft">{c.ending}</dd></div>
                        {c.note && <div><dt className="text-faint">Audience note</dt><dd className="text-soft">{c.note}</dd></div>}
                      </dl>
                      <div className="mt-auto flex flex-wrap items-center gap-2 pt-2">
                        {active
                          ? <><span className="flex min-h-9 items-center gap-1.5 text-sm text-key"><Check size={16} aria-hidden />In your project</span><Button className="ml-auto" onClick={() => go('pacing')}>Set the pacing</Button></>
                          : <Button onClick={() => promote(c)}>Promote to project</Button>}
                      </div>
                    </article>
                  );
                })}
              </div>
              <Button className="mt-4" icon={RefreshCw} disabled={busy} onClick={() => source && generate({ ...source, variation: source.variation + 1 })}>Try another batch</Button>
            </>
          )}
        </section>
      </div>

      <section className="mt-10 border-t border-line pt-8">
        <h2 className="text-lg font-semibold">Your story</h2>
        <p className="mb-4 text-soft">What the storyboard is drafted from. Promoting a concept fills this in.</p>
        <div className="grid max-w-5xl gap-4 md:grid-cols-2">
          <AreaField className="md:col-span-2" label="Logline" value={project.logline} onChange={(logline) => story({ logline }, 'logline')} />
          <AreaField label="Hook" value={project.hook} onChange={(hook) => story({ hook }, 'hook')} hint="Becomes the first shot." />
          <AreaField label="Ending" value={project.ending} onChange={(ending) => story({ ending }, 'ending')} hint="Becomes the last shot." />
          <TextField label="Motif" value={project.motif} onChange={(motif) => story({ motif }, 'motif')} hint="The prop or image the story turns on." placeholder="brass key" />
        </div>
      </section>
    </>
  );
}
