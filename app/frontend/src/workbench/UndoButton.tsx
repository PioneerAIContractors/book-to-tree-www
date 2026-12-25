/* "↶ Undo" on every screen: a small menu naming the newest change that can be taken back, and the way to all of
   them. Z does the same as choosing it, with no menu. */
import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import { NOTHING_TO_UNDO, SEE_ALL_CHANGES, UNDO, undoThis } from "../copy";
import { useWorkbench } from "./context";
import { useKeys } from "./keys";
import { useUndo } from "./UndoConfirm";

export default function UndoButton() {
  const { uid, workbench } = useWorkbench();
  const navigate = useNavigate();
  const { run, confirm, problem } = useUndo();
  const [open, setOpen] = useState(false);
  const here = useRef<HTMLDivElement>(null);
  const newest = workbench?.undo ?? null;

  useKeys({
    z: () => newest && run(newest.seq),
    Z: () => newest && run(newest.seq),
  });

  useEffect(() => {
    if (!open) return undefined;
    const away = (e: MouseEvent) => {
      if (here.current && !here.current.contains(e.target as Node)) setOpen(false);
    };
    const esc = (e: KeyboardEvent) => {
      if (e.key === "Escape") setOpen(false);
    };
    document.addEventListener("mousedown", away);
    document.addEventListener("keydown", esc);
    return () => {
      document.removeEventListener("mousedown", away);
      document.removeEventListener("keydown", esc);
    };
  }, [open]);

  return (
    <div className="cw-undo" ref={here}>
      <button type="button" className="cw-button cw-button-quiet" aria-haspopup="menu" aria-expanded={open}
        onClick={() => setOpen((o) => !o)}>
        {UNDO}
      </button>
      {open && (
        <div className="cw-undo-menu" role="menu">
          <button type="button" role="menuitem" disabled={!newest}
            onClick={() => {
              setOpen(false);
              if (newest) run(newest.seq);
            }}>
            {newest ? undoThis(newest.label) : NOTHING_TO_UNDO}
          </button>
          <button type="button" role="menuitem"
            onClick={() => {
              setOpen(false);
              navigate(`/books/${uid}/changes`);
            }}>
            {SEE_ALL_CHANGES}
          </button>
        </div>
      )}
      {problem && <p className="cw-problem" role="alert">{problem}</p>}
      {confirm}
    </div>
  );
}
