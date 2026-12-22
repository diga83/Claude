import { X, type LucideIcon } from 'lucide-react';
import { useEffect, useId, useRef, useState, type ButtonHTMLAttributes, type ReactNode } from 'react';

const BUTTON_STYLES = {
  primary: 'bg-key text-room font-semibold hover:bg-ink',
  plain: 'border border-edge/70 bg-raised text-ink hover:border-soft',
  quiet: 'text-soft hover:bg-raised hover:text-ink',
};

export function Button({
  look = 'plain', icon: Icon, className = '', children, ...props
}: ButtonHTMLAttributes<HTMLButtonElement> & { look?: keyof typeof BUTTON_STYLES; icon?: LucideIcon }) {
  return (
    <button
      type="button"
      className={`inline-flex min-h-9 shrink-0 items-center justify-center gap-2 rounded-md px-3 text-sm whitespace-nowrap transition-colors disabled:opacity-45 pointer-coarse:min-h-11 ${BUTTON_STYLES[look]} ${className}`}
      {...props}
    >
      {Icon && <Icon size={16} aria-hidden />}
      {children}
    </button>
  );
}

export function IconButton({
  icon: Icon, label, className = '', ...props
}: Omit<ButtonHTMLAttributes<HTMLButtonElement>, 'children'> & { icon: LucideIcon; label: string }) {
  return (
    <button
      type="button"
      aria-label={label}
      title={label}
      className={`grid size-9 shrink-0 place-items-center rounded-md text-soft transition-colors hover:bg-raised hover:text-ink disabled:opacity-35 pointer-coarse:size-11 ${className}`}
      {...props}
    >
      <Icon size={17} aria-hidden />
    </button>
  );
}

export function Field({ label, hint, children, className = '' }: { label: string; hint?: string; children: (id: string) => ReactNode; className?: string }) {
  const id = useId();
  return (
    <div className={`flex min-w-0 flex-col gap-1 ${className}`}>
      <label htmlFor={id} className="text-sm text-soft">{label}</label>
      {children(id)}
      {hint && <p className="text-xs text-faint">{hint}</p>}
    </div>
  );
}

interface TextProps {
  label: string;
  value: string;
  onChange: (value: string) => void;
  placeholder?: string;
  hint?: string;
  className?: string;
}

/** Text input, optionally with preset suggestions that still allow free text. */
export function TextField({ label, value, onChange, placeholder, hint, className, suggestions }: TextProps & { suggestions?: readonly string[] }) {
  const listId = useId();
  return (
    <Field label={label} hint={hint} className={className}>
      {(id) => (
        <>
          <input id={id} className="control" value={value} placeholder={placeholder} list={suggestions && listId} autoComplete="off" onChange={(e) => onChange(e.target.value)} />
          {suggestions && <datalist id={listId}>{suggestions.map((s) => <option key={s} value={s} />)}</datalist>}
        </>
      )}
    </Field>
  );
}

export function AreaField({ label, value, onChange, placeholder, hint, className, rows = 2 }: TextProps & { rows?: number }) {
  return (
    <Field label={label} hint={hint} className={className}>
      {(id) => <textarea id={id} rows={rows} className="control resize-y" value={value} placeholder={placeholder} onChange={(e) => onChange(e.target.value)} />}
    </Field>
  );
}

export function SelectField<T extends string>({ label, value, onChange, options, className }: {
  label: string; value: T; onChange: (v: T) => void; options: readonly { value: T; label: string }[]; className?: string;
}) {
  return (
    <Field label={label} className={className}>
      {(id) => (
        <select id={id} className="control" value={value} onChange={(e) => onChange(e.target.value as T)}>
          {options.map((o) => <option key={o.value} value={o.value}>{o.label}</option>)}
        </select>
      )}
    </Field>
  );
}

/** Commits on blur or Enter, so half-typed numbers never reach the project. */
export function NumberInput({ value, onCommit, min, max, step = 1, className = '', ...props }: {
  value: number; onCommit: (n: number) => void; min: number; max: number; step?: number; className?: string; id?: string; 'aria-label'?: string;
}) {
  const [draft, setDraft] = useState(String(value));
  useEffect(() => setDraft(String(value)), [value]);
  const commit = (text: string) => {
    const n = Number(text);
    if (!text.trim() || !Number.isFinite(n)) return setDraft(String(value));
    const next = Math.min(max, Math.max(min, Math.round(n / step) * step));
    setDraft(String(next));
    if (next !== value) onCommit(next);
  };
  return (
    <input
      type="number" inputMode="decimal" min={min} max={max} step={step} value={draft}
      className={`control tc ${className}`}
      onChange={(e) => {
        setDraft(e.target.value);
        // The spinner arrows give no inputType; typing does. Commit arrows at once.
        if (!(e.nativeEvent as InputEvent).inputType) commit(e.target.value);
      }}
      onBlur={(e) => commit(e.target.value)}
      onKeyDown={(e) => e.key === 'Enter' && commit(e.currentTarget.value)}
      {...props}
    />
  );
}

export function Segmented<T extends string>({ label, value, onChange, options, hideLabel }: {
  label: string; value: T | null; onChange: (v: T) => void; options: readonly { value: T; label: string }[]; hideLabel?: boolean;
}) {
  const id = useId();
  return (
    <div className="flex min-w-0 flex-col gap-1">
      <span id={id} className={hideLabel ? 'sr-only' : 'text-sm text-soft'}>{label}</span>
      <div role="group" aria-labelledby={id} className="flex w-fit max-w-full flex-wrap gap-1 rounded-lg bg-room p-1 ring-1 ring-line">
        {options.map((o) => (
          <button
            key={o.value} type="button" aria-pressed={o.value === value} onClick={() => onChange(o.value)}
            className={`min-h-8 rounded-md px-3 text-sm transition-colors pointer-coarse:min-h-11 ${o.value === value ? 'bg-key-dim font-semibold text-key' : 'text-soft hover:bg-raised hover:text-ink'}`}
          >
            {o.label}
          </button>
        ))}
      </div>
    </div>
  );
}

export function Switch({ label, checked, onChange }: { label: string; checked: boolean; onChange: (v: boolean) => void }) {
  return (
    <label className="inline-flex min-h-9 items-center gap-2.5 text-sm">
      <input type="checkbox" role="switch" className="peer sr-only" checked={checked} onChange={(e) => onChange(e.target.checked)} />
      <span aria-hidden className="relative h-5 w-9 shrink-0 rounded-full bg-edge transition-colors peer-checked:bg-key peer-focus-visible:outline-2 peer-focus-visible:outline-offset-2 peer-focus-visible:outline-key after:absolute after:top-0.5 after:left-0.5 after:size-4 after:rounded-full after:bg-room after:transition-transform peer-checked:after:translate-x-4" />
      {label}
    </label>
  );
}

const BADGE = {
  stop: 'bg-stop-dim text-stop', warm: 'bg-warm-dim text-warm', neutral: 'bg-raised text-soft', good: 'bg-good-dim text-good', key: 'bg-key-dim text-key',
};
export type Tint = keyof typeof BADGE;
export const Badge = ({ tint, children }: { tint: Tint; children: ReactNode }) => (
  <span className={`tc inline-flex items-center rounded px-1.5 py-0.5 text-xs font-semibold whitespace-nowrap ${BADGE[tint]}`}>{children}</span>
);

export function PageHeader({ title, intro, children }: { title: string; intro: string; children?: ReactNode }) {
  return (
    <header className="mb-6 flex flex-wrap items-end justify-between gap-x-8 gap-y-4">
      <div className="max-w-xl">
        <h1 className="text-2xl font-semibold">{title}</h1>
        <p className="mt-1 text-soft">{intro}</p>
      </div>
      {children && <div className="flex flex-wrap items-center gap-3">{children}</div>}
    </header>
  );
}

export const Empty = ({ title, children }: { title: string; children: ReactNode }) => (
  <div className="flex flex-col items-start gap-3 rounded-lg border border-dashed border-edge/70 p-6">
    <p className="font-semibold">{title}</p>
    <div className="max-w-prose text-soft">{children}</div>
  </div>
);

export const ErrorNote = ({ children }: { children: ReactNode }) => (
  <div role="alert" className="rounded-md bg-stop-dim px-3 py-2 text-sm text-stop">{children}</div>
);

/** Native dialog: focus trap, Escape and inert background come with it. */
export function Dialog({ title, onClose, side, children }: { title: string; onClose: () => void; side?: boolean; children: ReactNode }) {
  const ref = useRef<HTMLDialogElement>(null);
  const titleId = useId();
  useEffect(() => {
    const dialog = ref.current!;
    if (!dialog.open) dialog.showModal();
    return () => dialog.close();
  }, []);
  return (
    <dialog
      ref={ref} aria-labelledby={titleId}
      onCancel={(e) => { e.preventDefault(); onClose(); }}
      onMouseDown={(e) => e.target === e.currentTarget && onClose()}
      className={`bg-panel p-0 ${side
        ? 'animate-drawer m-0 ml-auto h-dvh max-h-none w-full max-w-2xl border-l border-line'
        : 'm-auto max-h-[90dvh] w-[calc(100%-2rem)] max-w-lg rounded-xl border border-line'}`}
    >
      <div className={`flex flex-col ${side ? 'h-full' : ''}`}>
        <div className="flex items-center justify-between border-b border-line py-3 pr-3 pl-5">
          <h2 id={titleId} className="text-lg font-semibold">{title}</h2>
          <IconButton icon={X} label="Close" onClick={onClose} />
        </div>
        {children}
      </div>
    </dialog>
  );
}
