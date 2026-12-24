import { createContext, useContext } from "react";
import type { Workbench } from "../types";

export interface WorkbenchValue {
  uid: string;
  title: string;
  team: boolean;
  /** The newest change Undo would take back, and the state of the book's builds; null until first read. */
  workbench: Workbench | null;
  /** Moves each time the tree may have changed (a build finished, a change was undone): screens read again. */
  version: number;
  /** Read the build state again now, and have every screen read again. */
  refresh(): void;
}

export const WorkbenchContext = createContext<WorkbenchValue | null>(null);

export function useWorkbench(): WorkbenchValue {
  const v = useContext(WorkbenchContext);
  if (!v) throw new Error("useWorkbench outside WorkbenchLayout");
  return v;
}
