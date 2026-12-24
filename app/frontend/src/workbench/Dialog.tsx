/* A box over the screen with one question or form in it: what opened it in small letters (the spec's screen 4),
   then its question. It takes the focus when it opens (the box itself, so a phone's keyboard stays down until a
   text box is touched), keeps Tab inside it, holds the page behind still, and gives the focus back to what opened
   it when it closes. Escape and a click outside close it. On a phone it fills the screen (workbench.css). */
import { type ReactNode, useEffect, useLayoutEffect, useRef, useState } from "react";

const FOCUSABLE = 'a[href], button:not([disabled]), input:not([disabled]), textarea:not([disabled]), '
  + 'select:not([disabled]), [tabindex]:not([tabindex="-1"])';

interface Props {
  title: string;
  /** What opened it, said above the title: "Fix a spelling or date", "Tell us". */
  from?: string;
  onClose(): void;
  children: ReactNode;
  wide?: boolean;
}

export default function Dialog({ title, from, onClose, children, wide }: Props) {
  const box = useRef<HTMLDivElement>(null);
  const close = useRef(onClose);
  useLayoutEffect(() => {
    close.current = onClose;
  });
  // What had the focus before the dialog, read before a text box inside it can take it.
  const [opener] = useState(() => document.activeElement as HTMLElement | null);

  useEffect(() => {
    const el = box.current;
    if (!el) return undefined;
    if (!el.contains(document.activeElement)) el.focus();
    const overflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        e.preventDefault();
        close.current();
        return;
      }
      if (e.key !== "Tab") return;
      const items = [...el.querySelectorAll<HTMLElement>(FOCUSABLE)];
      const at = document.activeElement;
      if (!items.length) {
        e.preventDefault();
      } else if (e.shiftKey && (at === items[0] || at === el || !el.contains(at))) {
        e.preventDefault();
        items[items.length - 1].focus();
      } else if (!e.shiftKey && (at === items[items.length - 1] || !el.contains(at))) {
        e.preventDefault();
        items[0].focus();
      }
    };
    document.addEventListener("keydown", onKey);
    return () => {
      document.removeEventListener("keydown", onKey);
      document.body.style.overflow = overflow;
      if (opener?.isConnected) opener.focus();
    };
  }, [opener]);

  return (
    <div className="cw-dialog-back" onMouseDown={(e) => e.target === e.currentTarget && onClose()}>
      <div className={`cw-dialog${wide ? " cw-dialog-wide" : ""}`} role="dialog" aria-modal="true" aria-label={title}
        tabIndex={-1} ref={box}>
        {from && <p className="cw-from">{from}</p>}
        <h2>{title}</h2>
        {children}
      </div>
    </div>
  );
}
