import {
  BENIGN_PHRASES, MINOR_BENIGN, MINOR_TERMS, POLICY_RULES, type PolicyCategory, type PolicyRule, type Severity,
} from '../data/policyRules';
import type { Strictness } from '../types';

export interface Finding {
  ruleId: string;
  category: PolicyCategory;
  severity: Severity;
  start: number;
  end: number;
  match: string;
  why: string;
  /** null when a person has to decide, or when the term is being excluded. */
  replacement: string | null;
  /** The term is being excluded ("no blood"), so it is only worth a notice. */
  negated: boolean;
}

export interface ScanOptions {
  strictness: Strictness;
  /** Set when a minor appears anywhere in the shot, not just in this field. */
  minorPresent?: boolean;
  /** The text is an avoid / negative-prompt list, so every term is an exclusion. */
  isAvoidList?: boolean;
}

export interface SanitizeResult {
  output: string;
  changed: boolean;
  /** What was found in the original text. */
  findings: Finding[];
  /** What is still there after rewriting: human decisions and exclusions. */
  remaining: Finding[];
}

const RANK: Record<Severity, number> = { block: 3, caution: 2, notice: 1 };

// Only words that commonly sit between a negator and the thing excluded, so that
// "without warning, blood sprays" is not mistaken for an exclusion.
const NEGATED =
  /\b(?:no|without|zero|avoid(?:ing)?|free of|free from|never show(?:s|ing)?)\s+(?:(?:any|visible|graphic|explicit|on-?screen|actual|real|blood|gore|nudity|violence|weapons?|guns?|drugs?|bodies|wounds?|and|or|nor|no)[\s,]+)*$/i;

const global = (re: RegExp) => new RegExp(re.source, re.flags.includes('g') ? re.flags : `${re.flags}g`);
const RULES = POLICY_RULES.map((rule) => ({ rule, re: global(rule.pattern) }));
const BENIGN = BENIGN_PHRASES.map(global);

/** Curly apostrophes to straight ones; same length, so offsets still line up. */
const normalize = (text: string) => text.replace(/[\u2018\u2019]/g, "'");

export const mentionsMinor = (text: string): boolean => MINOR_TERMS.test(text.replace(MINOR_BENIGN, ' '));

function resolveRewrite(rule: PolicyRule, match: string, before: string, after: string): string | null {
  if (rule.rewrite === null) return null;
  const text = typeof rule.rewrite === 'string' ? rule.rewrite : rule.rewrite({ match, before, after });
  // Keep sentence case. An all-caps match ("BLOOD") is treated as ordinary text.
  const startsSentence = /^\s*$|[.!?]\s+$/.test(before);
  return startsSentence && /^[A-Z]/.test(match) ? text[0].toUpperCase() + text.slice(1) : text;
}

export function scanText(raw: string, options: ScanOptions): Finding[] {
  if (!raw.trim()) return [];
  const text = normalize(raw);
  const benign = BENIGN.flatMap((re) => [...text.matchAll(re)].map((m) => [m.index, m.index + m[0].length]));
  const minor = options.minorPresent || mentionsMinor(text);
  const candidates: Finding[] = [];

  for (const { rule, re } of RULES) {
    const base = rule.severity[options.strictness];
    if (base === null) continue;
    for (const m of text.matchAll(re)) {
      const start = m.index;
      const end = start + m[0].length;
      if (benign.some(([s, e]) => start >= s && end <= e)) continue;

      const before = text.slice(0, start);
      const negated = Boolean(options.isAvoidList || (rule.negatable && NEGATED.test(before)));
      const unsafeMinor = minor && !negated && rule.category === 'Sexual content';
      candidates.push({
        ruleId: rule.id,
        category: rule.category,
        severity: negated ? 'notice' : unsafeMinor ? 'block' : base,
        start,
        end,
        match: raw.slice(start, end),
        why: unsafeMinor
          ? 'Sexual wording in a shot that involves a minor. This is never acceptable; remove it yourself.'
          : negated
            ? 'You are excluding this, which is fine. Some models still react to the word itself.'
            : rule.why,
        replacement: negated || unsafeMinor ? null : resolveRewrite(rule, m[0], before, text.slice(end)),
        negated,
      });
    }
  }

  // Where rules overlap, the longest phrase wins, then the higher severity.
  candidates.sort((a, b) => b.end - b.start - (a.end - a.start) || RANK[b.severity] - RANK[a.severity] || a.start - b.start);
  const kept: Finding[] = [];
  for (const c of candidates) if (!kept.some((k) => c.start < k.end && c.end > k.start)) kept.push(c);
  return kept.sort((a, b) => a.start - b.start);
}

/** "a naked man" becomes "a robed man", "an erotic" becomes "a confident". */
function fixArticle(before: string, replacement: string): string {
  return before.replace(/\b(a|an)(\s+)$/i, (_, article: string, space: string) => {
    const wanted = /^[aeiou]/i.test(replacement) ? 'an' : 'a';
    return (article[0] === 'A' ? wanted[0].toUpperCase() + wanted.slice(1) : wanted) + space;
  });
}

export function sanitizeText(text: string, options: ScanOptions): SanitizeResult {
  const findings = scanText(text, options);
  let output = '';
  let cursor = 0;
  for (const f of findings) {
    if (f.replacement === null) continue;
    output = fixArticle(output + text.slice(cursor, f.start), f.replacement) + f.replacement;
    cursor = f.end;
  }
  output += text.slice(cursor);
  return { output, changed: output !== text, findings, remaining: scanText(output, options) };
}

export function worstSeverity(findings: Finding[]): Severity | null {
  return findings.reduce<Severity | null>((worst, f) => (!worst || RANK[f.severity] > RANK[worst] ? f.severity : worst), null);
}
