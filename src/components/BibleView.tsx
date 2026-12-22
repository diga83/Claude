import { Copy, MapPin, Trash2, UserRound } from 'lucide-react';
import { createCharacter, createLocation, removeCharacter, removeLocation } from '../lib/project';
import { characterAnchor, locationAnchor } from '../lib/promptBuilder';
import { newId } from '../lib/id';
import type { Character, Location, Project } from '../types';
import { useStore } from './store';
import { AreaField, Button, Empty, IconButton, PageHeader, Switch, TextField } from './ui';

export const LockSwitch = () => {
  const { project, update } = useStore();
  return <Switch label="Lock in prompts" checked={project.lockPrompts} onChange={(lockPrompts) => update((p) => ({ ...p, lockPrompts }))} />;
};

export function BibleView() {
  const { project, update } = useStore();
  const add = (patch: (p: Project) => Partial<Project>) => update((p) => ({ ...p, ...patch(p) }));

  return (
    <>
      <PageHeader title="Bible" intro="Describe each person and place once. With anchors locked in, the exact wording goes into every shot that uses them, which reduces drift.">
        <LockSwitch />
      </PageHeader>
      <div className="grid gap-10 xl:grid-cols-2">
        <section>
          <div className="mb-3 flex items-center justify-between">
            <h2 className="text-lg font-semibold">Characters</h2>
            <Button icon={UserRound} onClick={() => add((p) => ({ characters: [...p.characters, createCharacter()] }))}>Add character</Button>
          </div>
          <div className="flex flex-col gap-4">
            {!project.characters.length && <Empty title="No characters yet">Add the people who appear more than once. Age, hair, one distinctive mark and a fixed outfit go a long way.</Empty>}
            {project.characters.map((c) => <CharacterCard key={c.id} card={c} />)}
          </div>
        </section>
        <section>
          <div className="mb-3 flex items-center justify-between">
            <h2 className="text-lg font-semibold">Locations</h2>
            <Button icon={MapPin} onClick={() => add((p) => ({ locations: [...p.locations, createLocation()] }))}>Add location</Button>
          </div>
          <div className="flex flex-col gap-4">
            {!project.locations.length && <Empty title="No locations yet">Add the places you return to. Name two or three things that are always in frame.</Empty>}
            {project.locations.map((l) => <LocationCard key={l.id} card={l} />)}
          </div>
        </section>
      </div>
    </>
  );
}

function CardShell({ name, usage, anchor, locked, onDuplicate, onDelete, children }: {
  name: string; usage: number; anchor: string; locked: boolean; onDuplicate: () => void; onDelete: () => void; children: React.ReactNode;
}) {
  return (
    <article className="rounded-lg bg-panel p-5">
      <div className="mb-2 flex items-center justify-between">
        <span className="text-sm text-faint">{usage ? `In ${usage} ${usage === 1 ? 'shot' : 'shots'}` : 'Not used yet'}</span>
        <div className="flex">
          <IconButton icon={Copy} label={`Duplicate ${name}`} onClick={onDuplicate} />
          <IconButton icon={Trash2} label={`Delete ${name}`} className="hover:!text-stop" onClick={onDelete} />
        </div>
      </div>
      <div className="grid gap-3 sm:grid-cols-2">{children}</div>
      {locked && (
        <div className="mt-4 border-t border-line pt-3 text-sm">
          <p className="text-faint">Added to every shot, word for word</p>
          <p className="mt-1 text-soft">{anchor}</p>
        </div>
      )}
    </article>
  );
}

function CharacterCard({ card }: { card: Character }) {
  const { project, update } = useStore();
  const set = (key: keyof Character) => (value: string) =>
    update((p) => ({ ...p, characters: p.characters.map((c) => (c.id === card.id ? { ...c, [key]: value } : c)) }), { key: `${card.id}.${key}` });
  const name = card.name || 'unnamed character';
  return (
    <CardShell
      name={name} anchor={characterAnchor(card)} locked={project.lockPrompts && Boolean(card.name.trim())}
      usage={project.shots.filter((s) => s.characterIds.includes(card.id)).length}
      onDuplicate={() => update((p) => ({ ...p, characters: [...p.characters, { ...card, id: newId(), name: card.name && `${card.name} copy` }] }))}
      onDelete={() => update((p) => removeCharacter(p, card.id), { notice: `Deleted ${name}` })}
    >
      <TextField className="sm:col-span-2" label="Name" value={card.name} onChange={set('name')} placeholder="Mara Voss" />
      <AreaField className="sm:col-span-2" label="Visual anchors" value={card.anchors} onChange={set('anchors')} placeholder="woman in her mid-40s, silver-streaked black hair, thin scar through the left eyebrow" />
      <AreaField label="Wardrobe" value={card.wardrobe} onChange={set('wardrobe')} placeholder="waxed olive work jacket" />
      <AreaField label="Lighting baseline" value={card.lighting} onChange={set('lighting')} placeholder="gentle side light on the face" />
    </CardShell>
  );
}

function LocationCard({ card }: { card: Location }) {
  const { project, update } = useStore();
  const set = (key: keyof Location) => (value: string) =>
    update((p) => ({ ...p, locations: p.locations.map((l) => (l.id === card.id ? { ...l, [key]: value } : l)) }), { key: `${card.id}.${key}` });
  const name = card.name || 'unnamed location';
  return (
    <CardShell
      name={name} anchor={locationAnchor(card)} locked={project.lockPrompts && Boolean(card.name.trim())}
      usage={project.shots.filter((s) => s.locationId === card.id).length}
      onDuplicate={() => update((p) => ({ ...p, locations: [...p.locations, { ...card, id: newId(), name: card.name && `${card.name} copy` }] }))}
      onDelete={() => update((p) => removeLocation(p, card.id), { notice: `Deleted ${name}` })}
    >
      <TextField className="sm:col-span-2" label="Name" value={card.name} onChange={set('name')} placeholder="Ferry terminal" />
      <AreaField className="sm:col-span-2" label="Visual anchors" value={card.anchors} onChange={set('anchors')} placeholder="long rows of blue moulded seats, rain-streaked glass wall" />
      <AreaField label="Set dressing" value={card.dressing} onChange={set('dressing')} placeholder="flickering departure board, one suitcase" />
      <AreaField label="Lighting baseline" value={card.lighting} onChange={set('lighting')} placeholder="greenish overhead tubes, wet reflections" />
    </CardShell>
  );
}
