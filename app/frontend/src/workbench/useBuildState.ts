/* The book's build state (D21). While a build is waiting or running, ask again every 2 seconds; when it is done,
   move `version` so the screen on show reads the new tree. */
import { useCallback, useEffect, useRef, useState } from "react";
import { api } from "../api";
import type { BuildState, Workbench } from "../types";

export const POLL_MS = 2000;

/** The tree is behind the changes, and no build has failed. */
export function isUpdating(build: BuildState): boolean {
  return !build.error && (build.building || build.builtThrough < build.latest);
}

export function useBuildState(uid: string) {
  const [workbench, setWorkbench] = useState<Workbench | null>(null);
  const [asks, setAsks] = useState(0);
  const [version, setVersion] = useState(0);
  const wasUpdating = useRef(false);

  useEffect(() => {
    let live = true;
    api.workbench(uid).then(
      (w) => {
        if (live) setWorkbench(w);
      },
      () => {
        // A failed read keeps the last state on screen; the next change or poll reads again.
      },
    );
    return () => {
      live = false;
    };
  }, [uid, asks]);

  const updating = workbench ? isUpdating(workbench.build) : false;

  useEffect(() => {
    if (updating) {
      wasUpdating.current = true;
      const t = setTimeout(() => setAsks((n) => n + 1), POLL_MS);
      return () => clearTimeout(t);
    }
    if (wasUpdating.current) {
      wasUpdating.current = false;
      setVersion((v) => v + 1);
    }
    return undefined;
  }, [updating, workbench]);

  const refresh = useCallback(() => {
    setAsks((n) => n + 1);
    setVersion((v) => v + 1);
  }, []);

  return { workbench, version, refresh, updating };
}
