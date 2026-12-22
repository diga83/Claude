import type { Project } from '../types';
import { formatSeconds, timecode, usedTime } from './pacing';
import { buildPrompt, shotParts, shotSizeLabel } from './promptBuilder';

export type ExportMode = 'prose' | 'list' | 'markdown' | 'json';

export const EXPORT_MODES: { value: ExportMode; label: string; hint: string }[] = [
  { value: 'prose', label: 'Clean prose', hint: 'One paragraph per shot and nothing around it. Paste straight into a video model.' },
  { value: 'list', label: 'Numbered list', hint: 'Shot number, timing and prompt on each line.' },
  { value: 'markdown', label: 'Markdown script', hint: 'A readable script with the concept, Bible and every field.' },
  { value: 'json', label: 'JSON storyboard', hint: 'Structured data for pipelines, with the finished prompt on every shot.' },
];

const starts = (project: Project): number[] => {
  let t = 0;
  return project.shots.map((s) => (t += s.duration) - s.duration);
};

export const toProse = (project: Project): string => project.shots.map((s) => buildPrompt(s, project)).join('\n\n');

export const toNumberedList = (project: Project): string =>
  project.shots.map((s, i) => `${i + 1}. [${s.size}, ${formatSeconds(s.duration)}] ${buildPrompt(s, project)}`).join('\n');

export function toMarkdown(project: Project): string {
  const at = starts(project);
  const out: string[] = [`# ${project.title || 'Untitled film'}`, ''];
  if (project.logline) out.push(`> ${project.logline}`, '');
  out.push(
    `**Runtime:** ${timecode(usedTime(project.shots))} of ${timecode(project.totalDuration)}  `,
    `**Aspect ratio:** ${project.aspectRatio}  `,
    `**Shots:** ${project.shots.length}`, '',
  );
  if (project.hook) out.push(`**Hook:** ${project.hook}`, '');
  if (project.ending) out.push(`**Ending:** ${project.ending}`, '');

  const row = (label: string, value: string) => (value.trim() ? [`- **${label}:** ${value.trim().replace(/\s*\n\s*/g, ' ')}`] : []);
  if (project.characters.length || project.locations.length) out.push('## Bible', '');
  for (const c of project.characters)
    out.push(`### ${c.name || 'Unnamed character'}`, '', ...row('Anchors', c.anchors), ...row('Wardrobe', c.wardrobe), ...row('Lighting', c.lighting), '');
  for (const l of project.locations)
    out.push(`### ${l.name || 'Unnamed location'}`, '', ...row('Anchors', l.anchors), ...row('Set dressing', l.dressing), ...row('Lighting', l.lighting), '');

  out.push('## Shots', '');
  project.shots.forEach((s, i) => {
    const p = shotParts(s, project);
    out.push(
      `### Shot ${i + 1}: ${shotSizeLabel(s)} (${timecode(at[i])} to ${timecode(at[i] + s.duration)})`, '',
      ...row('Setting', p.setting), ...row('Characters', p.characters.join(' ')), ...row('Action', p.action),
      ...row('Camera', p.camera), ...row('Lighting', p.lighting), ...row('Lens', s.lens), ...row('Audio', p.audio), ...row('Avoid', p.avoid), '',
    );
  });
  return `${out.join('\n').trimEnd()}\n`;
}

export function toStoryboard(project: Project) {
  const at = starts(project);
  const name = <T extends { id: string; name: string }>(items: T[], id: string | null) => items.find((x) => x.id === id)?.name ?? null;
  return {
    format: 'frameforge.storyboard',
    version: 1,
    title: project.title,
    logline: project.logline,
    aspectRatio: project.aspectRatio,
    targetDuration: project.totalDuration,
    actualDuration: usedTime(project.shots),
    anchorsLocked: project.lockPrompts,
    characters: project.characters.map(({ id: _, ...c }) => c),
    locations: project.locations.map(({ id: _, ...l }) => l),
    shots: project.shots.map((s, i) => ({
      number: i + 1,
      start: at[i],
      duration: s.duration,
      size: s.size,
      movement: s.movement,
      lighting: s.lighting,
      lens: s.lens,
      action: s.action,
      audio: s.audio,
      avoid: s.avoid.split(/[,;\n]/).map((t) => t.trim()).filter(Boolean),
      characters: s.characterIds.flatMap((id) => name(project.characters, id) ?? []),
      location: name(project.locations, s.locationId),
      prompt: buildPrompt(s, project),
    })),
  };
}

export function renderExport(project: Project, mode: ExportMode): string {
  switch (mode) {
    case 'prose': return toProse(project);
    case 'list': return toNumberedList(project);
    case 'markdown': return toMarkdown(project);
    case 'json': return JSON.stringify(toStoryboard(project), null, 2);
  }
}

export function fileSlug(title: string): string {
  return title.normalize('NFKD').replace(/[^\w\s-]/g, '').trim().toLowerCase().replace(/[\s_-]+/g, '-').slice(0, 60) || 'untitled-film';
}
