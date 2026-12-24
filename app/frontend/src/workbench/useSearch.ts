/* The people a search box finds, asked FIND_WAIT_MS after the last key: null while the box is empty. */
import { useEffect, useState } from "react";
import { api } from "../api";
import type { PersonRow } from "../types";
import { FIND_WAIT_MS } from "./FindBox";

export function useSearch(uid: string, q: string): { q: string; rows: PersonRow[] } | null {
  const [found, setFound] = useState<{ q: string; rows: PersonRow[] } | null>(null);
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
          if (live) setFound({ q: needle, rows: r.people });
        },
        () => {
          if (live) setFound({ q: needle, rows: [] });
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
