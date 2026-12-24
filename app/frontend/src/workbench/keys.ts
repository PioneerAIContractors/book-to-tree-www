/* The keys (never needed: every one has a button). No key acts while the person is typing or while a dialog is
   open over the screen, and the browser's own shortcuts (Ctrl, Cmd, Alt) are left alone. */
import { useEffect, useLayoutEffect, useRef } from "react";

export function isTyping(target: EventTarget | null): boolean {
  const el = target as HTMLElement | null;
  if (!el || typeof el.tagName !== "string") return false;
  const tag = el.tagName.toLowerCase();
  if (tag === "input" || tag === "textarea" || tag === "select") return true;
  return el.isContentEditable || !!el.closest?.('[contenteditable=""], [contenteditable="true"]');
}

export function useKeys(map: Record<string, () => void>): void {
  const current = useRef(map);
  useLayoutEffect(() => {
    current.current = map;
  });
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.ctrlKey || e.metaKey || e.altKey || e.defaultPrevented || isTyping(e.target)) return;
      if (document.querySelector('[aria-modal="true"]')) return;
      const act = current.current[e.key];
      if (!act) return;
      e.preventDefault();
      act();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);
}
