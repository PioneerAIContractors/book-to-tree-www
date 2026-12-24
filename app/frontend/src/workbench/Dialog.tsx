/* A box over the screen with one question or form in it: what opened it in small letters (the spec's screen 4),
   then its question. Escape and a click outside close it. */
import type { ReactNode } from "react";

interface Props {
  title: string;
  /** What opened it, said above the title: "Fix a spelling or date", "Tell us". */
  from?: string;
  onClose(): void;
  children: ReactNode;
  wide?: boolean;
}

export default function Dialog({ title, from, onClose, children, wide }: Props) {
  return (
    <div className="cw-dialog-back" onMouseDown={(e) => e.target === e.currentTarget && onClose()}>
      <div className={`cw-dialog${wide ? " cw-dialog-wide" : ""}`} role="dialog" aria-modal="true" aria-label={title}
        onKeyDown={(e) => {
          if (e.key === "Escape") onClose();
        }}>
        {from && <p className="cw-from">{from}</p>}
        <h2>{title}</h2>
        {children}
      </div>
    </div>
  );
}
