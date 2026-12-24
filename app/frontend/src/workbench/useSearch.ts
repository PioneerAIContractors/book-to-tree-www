/* The people a search box finds, asked FIND_WAIT_MS after the last key: null while the box is empty. A search that
   failed says so (`failed`), so a screen never shows it as a search that found no one. */
import { useEffect, useState } from "react";
import { api } from "../api";
import type { PersonRow } from "../types";
import { FIND_WAIT_MS } from "./FindBox";

export interface Found {
  q: string;
  rows: PersonRow[];
  failed: boolean;
}

export function useSearch(uid: string, q: string): Found | null {
  const [found, setFound] = useState<Found | null>(null);
  const needle = q.trim();
  useEffect(() => {
    if (!needle) {
      setFound(null);
      return undefined;
    }
    let live = true;
    const t = setTimeout(() => {
      api.search(uid, needle, { offset: 0 }).then(
        (r) => {
          if (live) setFound({ q: needle, rows: r.people, failed: false });
        },
        () => {
          if (live) setFound({ q: needle, rows: [], failed: true });
        },
      );
    }, FIND_WAIT_MS);
    return () => {
      live = false;
      clearTimeout(t);
    };
  }, [uid, needle]);
  return needle ? found : null;
}
