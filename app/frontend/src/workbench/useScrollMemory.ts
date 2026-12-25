/* Back and Forward return to where the page was scrolled. Each screen reads its data after it opens, so a page
   is short at first ("Loading…") and the browser's own restoring finds nothing to scroll to, and lands at the
   top. This keeps the place of every visit (by the router's key for it, in this tab's session storage, so a
   reload keeps them too) and, on Back or Forward, goes back to it as the page grows, until it gets there, the
   reader scrolls or taps first, or a few seconds pass. */
import { useEffect, useLayoutEffect, useRef } from "react";
import { useLocation, useNavigationType } from "react-router-dom";

const STORE = "cw-scroll";
/** How long Back waits for a page to grow tall enough. */
export const RESTORE_WAIT_MS = 4000;
/** The most visits remembered; the oldest go first. */
const KEEP = 200;
/** The reader moving the page themselves ends the wait. */
const USER_INPUT = ["wheel", "touchstart", "keydown", "mousedown"] as const;

function read(): Record<string, number> {
  try {
    const v = JSON.parse(sessionStorage.getItem(STORE) || "{}");
    return v && typeof v === "object" ? v : {};
  } catch {
    return {};
  }
}

function write(places: Record<string, number>) {
  const keys = Object.keys(places);
  for (const k of keys.slice(0, Math.max(0, keys.length - KEEP))) delete places[k];
  try {
    sessionStorage.setItem(STORE, JSON.stringify(places));
  } catch {
    // A full or blocked storage only loses the places after a reload.
  }
}

export function useScrollMemory() {
  const { key } = useLocation();
  const how = useNavigationType();
  const here = useRef(key);
  const restoring = useRef(false);
  const places = useRef<Record<string, number> | null>(null);
  const placesNow = () => (places.current ??= read());

  // Keep the place of the visit on show as it scrolls; the browser's own restoring is turned off meanwhile.
  useEffect(() => {
    const before = history.scrollRestoration;
    history.scrollRestoration = "manual";
    let frame = 0;
    const onScroll = () => {
      if (restoring.current) return;
      const all = placesNow();
      delete all[here.current];
      all[here.current] = window.scrollY;
      cancelAnimationFrame(frame);
      frame = requestAnimationFrame(() => write(all));
    };
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => {
      window.removeEventListener("scroll", onScroll);
      cancelAnimationFrame(frame);
      history.scrollRestoration = before;
    };
  }, []);

  // A new visit takes over before the browser reports the scroll its shorter page causes.
  useLayoutEffect(() => {
    here.current = key;
    if (how !== "POP") return undefined;
    const target = placesNow()[key];
    if (target === undefined) return undefined;

    restoring.current = true;
    let timer = 0;
    let watch: ResizeObserver | null = null;
    const stop = () => {
      restoring.current = false;
      clearTimeout(timer);
      watch?.disconnect();
      for (const e of USER_INPUT) window.removeEventListener(e, stop);
    };
    const tryNow = () => {
      window.scrollTo(0, target);
      if (Math.abs(window.scrollY - target) < 2) stop();
    };
    tryNow();
    if (!restoring.current) return undefined;
    watch = typeof ResizeObserver === "undefined" ? null : new ResizeObserver(tryNow);
    watch?.observe(document.body);
    timer = window.setTimeout(stop, RESTORE_WAIT_MS);
    for (const e of USER_INPUT) window.addEventListener(e, stop, { passive: true });
    return stop;
  }, [key, how]);
}
