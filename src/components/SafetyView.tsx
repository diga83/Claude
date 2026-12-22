import { ClipboardCopy, ShieldCheck, WandSparkles } from 'lucide-react';
import { useState } from 'react';
import { STRICTNESS } from '../data/options';
import { applyRewrites, canRewrite, itemSeverity, type ItemReview } from '../lib/review';
import { sanitizeText } from '../lib/sanitizer';
import { useCopy, type View } from './hooks';
import { FieldFindings, SEVERITY } from './SafetyReview';
import { useStore } from './store';
import { AreaField, Badge, Button, PageHeader, Segmented, Switch } from './ui';

export function SafetyView({ reviews, go }: { reviews: ItemReview[]; go: (v: View) => void }) {
  const { project, update } = useStore();
  const [compare, setCompare] = useState(false);
  const rewritable = reviews.filter(canRewrite);

  const edit = (item: ItemReview) => {
    go(item.kind === 'shot' ? 'storyboard' : 'bible');
    if (item.kind === 'shot') setTimeout(() => document.getElementById(`shot-${item.id}`)?.scrollIntoView({ block: 'start' }), 60);
  };

  return (
    <>
      <PageHeader title="Safety" intro="A pre-flight check for wording that video models and broadcasters refuse. It runs in your browser and is a guide, not a guarantee.">
        <Segmented label="Strictness" hideLabel value={project.strictness} onChange={(strictness) => update((p) => ({ ...p, strictness }))} options={STRICTNESS} />
      </PageHeader>

      <section aria-label="Findings" className="max-w-4xl">
        {!reviews.length ? (
          <p className="flex items-center gap-2 rounded-lg bg-good-dim px-4 py-3 text-good"><ShieldCheck size={18} aria-hidden />
            {project.shots.length || project.characters.length ? 'Nothing flagged in your shots or Bible.' : 'Nothing to check yet. Shots and Bible cards are checked as you write them.'}
          </p>
        ) : (
          <>
            <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
              <Switch label="Show before and after" checked={compare} onChange={setCompare} />
              <Button
                look="primary" icon={WandSparkles} disabled={!rewritable.length}
                onClick={() => update((p) => applyRewrites(p, rewritable), { notice: `Rewrote ${rewritable.length} ${rewritable.length === 1 ? 'item' : 'items'}` })}
              >
                Rewrite all safe
              </Button>
            </div>
            <div className="flex flex-col gap-4">
              {reviews.map((item) => {
                const severity = SEVERITY[itemSeverity(item)!];
                return (
                  <article key={`${item.kind}-${item.id}`} className="rounded-lg bg-panel p-5">
                    <div className="mb-3 flex flex-wrap items-center gap-2">
                      <h2 className="font-semibold">{item.title}</h2>
                      <Badge tint={severity.tint}>{severity.label}</Badge>
                      <div className="ml-auto flex gap-2">
                        <Button look="quiet" onClick={() => edit(item)}>Edit</Button>
                        {canRewrite(item) && (
                          <Button icon={WandSparkles} onClick={() => update((p) => applyRewrites(p, [item]), { notice: `Rewrote ${item.title}` })}>Rewrite safe</Button>
                        )}
                      </div>
                    </div>
                    <div className="flex flex-col gap-4">{item.fields.map((f) => <FieldFindings key={f.key} field={f} compare={compare} />)}</div>
                  </article>
                );
              })}
            </div>
          </>
        )}
      </section>

      <Scratchpad compare={compare} />
    </>
  );
}

function Scratchpad({ compare }: { compare: boolean }) {
  const { project } = useStore();
  const copy = useCopy();
  const [text, setText] = useState('');
  const result = sanitizeText(text, { strictness: project.strictness });
  return (
    <section className="mt-10 max-w-4xl border-t border-line pt-8">
      <h2 className="text-lg font-semibold">Check any text</h2>
      <p className="mb-4 text-soft">Paste a prompt from somewhere else. Nothing here is saved.</p>
      <AreaField label="Prompt" rows={3} value={text} onChange={setText} placeholder="The knight stabs the guard under a blood moon." />
      {text.trim() && (
        <div className="mt-4 flex flex-col gap-4 rounded-lg bg-panel p-5">
          {result.findings.length
            ? <FieldFindings hideLabel field={{ key: 'scratch', label: 'Prompt', text, result }} compare={compare || result.changed} />
            : <p className="text-good">Nothing flagged.</p>}
          {result.changed && (
            <div className="flex gap-2">
              <Button icon={WandSparkles} onClick={() => setText(result.output)}>Rewrite safe</Button>
              <Button icon={ClipboardCopy} onClick={() => copy(result.output, 'Safe version copied')}>Copy safe version</Button>
            </div>
          )}
        </div>
      )}
    </section>
  );
}
