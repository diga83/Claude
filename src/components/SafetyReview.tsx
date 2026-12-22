import { diffWords } from '../lib/diff';
import type { FieldReview } from '../lib/review';
import type { Finding } from '../lib/sanitizer';
import type { Severity } from '../data/policyRules';
import { Badge, type Tint } from './ui';

export const SEVERITY: Record<Severity, { label: string; tint: Tint }> = {
  block: { label: 'Blocked', tint: 'stop' },
  caution: { label: 'Caution', tint: 'warm' },
  notice: { label: 'Notice', tint: 'neutral' },
};
const MARK: Record<Severity, string> = {
  block: 'bg-stop-dim text-stop decoration-solid', caution: 'bg-warm-dim text-warm decoration-dashed', notice: 'bg-raised text-ink decoration-dotted',
};

export function Highlighted({ text, findings }: { text: string; findings: Finding[] }) {
  let cursor = 0;
  return (
    <p className="whitespace-pre-wrap">
      {findings.map((f) => {
        const plain = text.slice(cursor, f.start);
        cursor = f.end;
        return (
          <span key={f.start}>
            {plain}
            <mark title={`${SEVERITY[f.severity].label}: ${f.category}`} className={`rounded-sm px-0.5 underline underline-offset-4 ${MARK[f.severity]}`}>{f.match}</mark>
          </span>
        );
      })}
      {text.slice(cursor)}
    </p>
  );
}

export function BeforeAfter({ before, after }: { before: string; after: string }) {
  const parts = diffWords(before, after);
  const side = (skip: 'added' | 'removed', Tag: 'del' | 'ins', style: string) =>
    parts.filter((p) => p.type !== skip).map((p, i) => (p.type === 'same' ? <span key={i}>{p.text}</span> : <Tag key={i} className={style}>{p.text}</Tag>));
  return (
    <div className="grid gap-3 sm:grid-cols-2">
      <div className="rounded-md bg-room p-3"><p className="mb-1 text-xs text-faint">Before</p><p className="whitespace-pre-wrap">{side('added', 'del', 'rounded-sm bg-stop-dim text-stop')}</p></div>
      <div className="rounded-md bg-room p-3"><p className="mb-1 text-xs text-faint">After</p><p className="whitespace-pre-wrap">{side('removed', 'ins', 'rounded-sm bg-good-dim text-good no-underline')}</p></div>
    </div>
  );
}

export function FindingList({ findings }: { findings: Finding[] }) {
  return (
    <ul className="flex flex-col gap-1.5 text-sm">
      {findings.map((f) => (
        <li key={f.start} className="flex items-baseline gap-2">
          <Badge tint={SEVERITY[f.severity].tint}>{SEVERITY[f.severity].label}</Badge>
          <span className="min-w-0 text-soft"><span className="font-semibold text-ink">{f.match}</span> ({f.category.toLowerCase()}). {f.why}{f.replacement === null && !f.negated && ' No automatic rewrite.'}</span>
        </li>
      ))}
    </ul>
  );
}

export function FieldFindings({ field, compare, hideLabel }: { field: FieldReview; compare: boolean; hideLabel?: boolean }) {
  const { result, text, label } = field;
  return (
    <div className="flex flex-col gap-2">
      {!hideLabel && <p className="text-sm text-faint">{label}</p>}
      {compare && result.changed ? <BeforeAfter before={text} after={result.output} /> : <Highlighted text={text} findings={result.findings} />}
      <FindingList findings={result.findings} />
    </div>
  );
}
