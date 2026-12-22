import { SHOT_SIZES } from '../data/options';
import type { Character, Location, Project, Shot } from '../types';

export const shotSizeLabel = (shot: Shot): string => SHOT_SIZES.find((s) => s.value === shot.size)?.label ?? shot.size;

const strip = (text: string) => text.trim().replace(/[\s.,;]+$/, '');
const sentence = (text: string) => {
  const t = text.trim();
  if (!t) return '';
  const capped = t[0].toUpperCase() + t.slice(1);
  return /[.!?]["\u201d]?$/.test(capped) ? capped : `${capped}.`;
};

/** The exact text injected into every shot this card appears in. */
export function characterAnchor(c: Character): string {
  const details = [strip(c.anchors), c.wardrobe.trim() && `wearing ${strip(c.wardrobe)}`, c.lighting.trim() && `lighting: ${strip(c.lighting)}`];
  const text = details.filter(Boolean).join(', ');
  return text ? `${c.name.trim()}: ${text}.` : `${c.name.trim()}.`;
}

export function locationAnchor(l: Location): string {
  const details = [strip(l.anchors), strip(l.dressing), l.lighting.trim() && `baseline light: ${strip(l.lighting)}`];
  const text = details.filter(Boolean).join(', ');
  return text ? `${l.name.trim()}: ${text}.` : `${l.name.trim()}.`;
}

export interface ShotParts {
  framing: string;
  setting: string;
  characters: string[];
  action: string;
  camera: string;
  lighting: string;
  audio: string;
  avoid: string;
}

type BuildContext = Pick<Project, 'characters' | 'locations' | 'lockPrompts' | 'aspectRatio'>;

export function shotParts(shot: Shot, project: BuildContext): ShotParts {
  const cast = shot.characterIds.flatMap((id) => project.characters.find((c) => c.id === id) ?? []);
  const place = project.locations.find((l) => l.id === shot.locationId);
  return {
    framing: [shotSizeLabel(shot), strip(shot.lens), project.aspectRatio, `${shot.duration} seconds`].filter(Boolean).join(', '),
    setting: place ? (project.lockPrompts ? locationAnchor(place) : place.name.trim()) : '',
    characters: cast.map((c) => (project.lockPrompts ? characterAnchor(c) : c.name.trim())),
    action: shot.action.trim(),
    camera: strip(shot.movement),
    lighting: strip(shot.lighting),
    audio: shot.audio.trim(),
    avoid: strip(shot.avoid),
  };
}

/** One paragraph, ready to paste into a video model. */
export function buildPrompt(shot: Shot, project: BuildContext): string {
  const p = shotParts(shot, project);
  const cast = project.lockPrompts ? p.characters.join(' ') : p.characters.length ? `Featuring ${p.characters.join(' and ')}.` : '';
  return [
    sentence(p.framing),
    p.setting && (project.lockPrompts ? `Setting, ${p.setting}` : sentence(`Setting: ${p.setting}`)),
    cast,
    sentence(p.action),
    p.camera && sentence(`Camera: ${p.camera}`),
    p.lighting && sentence(`Lighting: ${p.lighting}`),
    p.audio && sentence(`Audio: ${p.audio}`),
    p.avoid && sentence(`Avoid: ${p.avoid}`),
  ].filter(Boolean).join(' ');
}
