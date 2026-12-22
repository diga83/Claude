import { Check, TriangleAlert, Undo2, X } from 'lucide-react';
import { useEffect, useRef } from 'react';
import { useStore } from './store';
import { Button, IconButton } from './ui';

/** Shown as a popover, so it sits above open dialogs as well as the page. */
export function Toast() {
  const { notice, dismiss, undo } = useStore();
  const ref = useRef<HTMLDivElement>(null);
  const id = notice?.id;

  useEffect(() => {
    const el = ref.current;
    if (id === undefined || !el) return;
    // Re-showing moves it to the top of the stack, above a dialog opened since.
    if (el.matches(':popover-open')) el.hidePopover();
    el.showPopover();
    const timer = setTimeout(() => dismiss(id), notice?.undo || notice?.tone === 'stop' ? 7000 : 2500);
    return () => {
      clearTimeout(timer);
      if (el.isConnected && el.matches(':popover-open')) el.hidePopover();
    };
  }, [id]);

  return (
    <div ref={ref} popover="manual" role="status" aria-live="polite" className="fixed inset-auto bottom-6 left-1/2 m-0 -translate-x-1/2 lg:left-6 lg:translate-x-0 border-0 bg-transparent p-0 text-ink">
      {notice && (
        <div key={notice.id} className="animate-toast flex max-w-[calc(100vw-2rem)] items-center gap-2 rounded-lg border border-edge bg-raised py-1.5 pr-1.5 pl-4 text-sm shadow-xl shadow-black/50">
          {notice.tone === 'good' ? <Check size={16} className="shrink-0 text-good" aria-hidden /> : <TriangleAlert size={16} className="shrink-0 text-stop" aria-hidden />}
          <span className="mr-2">{notice.text}</span>
          {notice.undo && <Button look="quiet" icon={Undo2} className="!text-key" onClick={undo}>Undo</Button>}
          <IconButton icon={X} label="Dismiss" onClick={() => dismiss(notice.id)} />
        </div>
      )}
    </div>
  );
}
