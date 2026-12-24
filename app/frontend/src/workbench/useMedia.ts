/* Whether a CSS media query holds now, following it as the window changes. Only for what CSS cannot do alone, such
   as how many cards make a row; the layout itself is in workbench.css. */
import { useCallback, useSyncExternalStore } from "react";

/** Below this the screens narrow to a tablet's layout: workbench.css's `@media (max-width: 1023px)`. */
export const TABLET = "(max-width: 1023px)";

export function useMedia(query: string): boolean {
  const subscribe = useCallback((changed: () => void) => {
    const list = window.matchMedia?.(query);
    list?.addEventListener?.("change", changed);
    return () => list?.removeEventListener?.("change", changed);
  }, [query]);
  return useSyncExternalStore(subscribe, () => window.matchMedia?.(query).matches ?? false, () => false);
}
