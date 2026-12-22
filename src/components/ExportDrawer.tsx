import { ClipboardCopy, Download } from 'lucide-react';
import { useState } from 'react';
import { EXPORT_MODES, fileSlug, renderExport, type ExportMode } from '../lib/exporters';
import { download, useCopy, type View } from './hooks';
import { useStore } from './store';
import { Button, Dialog, Segmented } from './ui';

export function ExportDrawer({ blocks, lintErrors, onClose, go }: { blocks: number; lintErrors: number; onClose: () => void; go: (v: View) => void }) {
  const { project, notify } = useStore();
  const copy = useCopy();
  const [mode, setMode] = useState<ExportMode>('prose');
  const empty = !project.shots.length;
  const output = empty ? '' : renderExport(project, mode);
  const current = EXPORT_MODES.find((m) => m.value === mode)!;
  const slug = fileSlug(project.title);

  const save = (format: 'json' | 'markdown', extension: string, type: string) => {
    download(`${slug}-storyboard.${extension}`, renderExport(project, format), type);
    notify(`Downloaded ${slug}-storyboard.${extension}`);
  };

  return (
    <Dialog side title="Export" onClose={onClose}>
      <div className="flex min-h-0 flex-1 flex-col gap-4 p-5">
        {empty ? (
          <div className="flex flex-col items-start gap-3"><p className="text-soft">There are no shots to export yet.</p><Button onClick={() => go('storyboard')}>Go to the storyboard</Button></div>
        ) : (
          <>
            {(blocks > 0 || lintErrors > 0) && (
              <div className="flex flex-wrap items-center gap-2 rounded-md bg-warm-dim py-2 pr-2 pl-3 text-sm text-warm">
                <span className="mr-auto">
                  {[blocks && `${blocks} blocked ${blocks === 1 ? 'term' : 'terms'}`, lintErrors && `${lintErrors} ${lintErrors === 1 ? 'shot needs' : 'shots need'} a fix`].filter(Boolean).join(' and ')}. You can still export.
                </span>
                <Button look="quiet" className="!text-ink" onClick={() => go(blocks ? 'safety' : 'storyboard')}>Review</Button>
              </div>
            )}
            <Segmented label="Format" value={mode} onChange={setMode} options={EXPORT_MODES} />
            <p className="text-sm text-soft">{current.hint}</p>
            <pre tabIndex={0} aria-label="Export preview" className={`min-h-0 flex-1 overflow-auto rounded-md bg-room p-4 text-sm ${mode === 'json' ? 'font-mono' : 'font-sans'} whitespace-pre-wrap [overflow-wrap:anywhere] ring-1 ring-line`}>{output}</pre>
            <div className="flex flex-wrap gap-2">
              <Button look="primary" icon={ClipboardCopy} onClick={() => copy(output, `All ${project.shots.length} shots copied`)}>Copy all</Button>
              <Button icon={Download} onClick={() => save('json', 'json', 'application/json')}>Download .json</Button>
              <Button icon={Download} onClick={() => save('markdown', 'md', 'text/markdown')}>Download .md</Button>
            </div>
          </>
        )}
      </div>
    </Dialog>
  );
}
