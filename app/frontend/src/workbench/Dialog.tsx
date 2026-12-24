/* A box over the screen with one question or form in it. Escape and a click outside close it. */
import type { ReactNode } from "react";

interface Props {
  title: string;
  onClose(): void;
  children: ReactNode;
  wide?: boolean;
}

export default function Dialog({ title, onClose, children, wide }: Props) {
  return (
    <div className="cw-dialog-back" onMouseDown={(e) => e.target === e.currentTarget && onClose()}>
      <div className={`cw-dialog${wide ? " cw-dialog-wide" : ""}`} role="dialog" aria-modal="true" aria-label={title}
        onKeyDown={(e) => {
          if (e.key === "Escape") onClose();
        }}>
        <h2>{title}</h2>
        {children}
      </div>
    </div>
  );
}
