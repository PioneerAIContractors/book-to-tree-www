/* Undo, and the question it asks first when later changes depend on the one being taken back (a change that
   names a person an earlier change made). Shared by the Undo button, the Z key and My changes. */
import { useRef, useState } from "react";
import { ApiError } from "@/ApiError";
import { api } from "../api";
import { ALSO_UNDOES, KEEP_THEM, SOMETHING_WRONG, undoAll } from "../copy";
import type { Change } from "../types";
import { useWorkbench } from "./context";

function dependentsOf(e: unknown): Change[] {
  if (!(e instanceof ApiError) || e.status !== 409) return [];
  const deps = (e.body as { dependents?: unknown } | null)?.dependents;
  return Array.isArray(deps) ? (deps as Change[]) : [];
}

interface ConfirmProps {
  dependents: Change[];
  onConfirm(): void;
  onKeep(): void;
}

export function UndoConfirm({ dependents, onConfirm, onKeep }: ConfirmProps) {
  return (
    <div className="cw-confirm" role="dialog" aria-modal="true" aria-label={ALSO_UNDOES}>
      <p className="cw-confirm-head">{ALSO_UNDOES}</p>
      <ul>
        {dependents.map((c) => (
          <li key={c.seq}>{c.label}</li>
        ))}
      </ul>
      <div className="cw-confirm-actions">
        <button type="button" className="cw-button" onClick={onConfirm}>
          {undoAll(dependents.length + 1)}
        </button>
        <button type="button" className="cw-button cw-button-quiet" onClick={onKeep}>
          {KEEP_THEM}
        </button>
      </div>
    </div>
  );
}

/** `run(seq)` undoes a change; when later changes depend on it, `confirm` is the question to show. */
export function useUndo() {
  const { uid, refresh } = useWorkbench();
  const [pending, setPending] = useState<{ seq: number; dependents: Change[] } | null>(null);
  const [problem, setProblem] = useState("");
  const busy = useRef(false);

  const run = (seq: number, withDependents = false) => {
    if (busy.current) return;
    busy.current = true;
    setProblem("");
    api.undo(uid, seq, withDependents).then(
      () => {
        busy.current = false;
        setPending(null);
        refresh();
      },
      (e) => {
        busy.current = false;
        const deps = dependentsOf(e);
        if (deps.length && !withDependents) setPending({ seq, dependents: deps });
        else {
          setPending(null);
          setProblem(e instanceof ApiError ? e.message : SOMETHING_WRONG);
        }
      },
    );
  };

  const confirm = pending ? (
    <UndoConfirm
      dependents={pending.dependents}
      onConfirm={() => run(pending.seq, true)}
      onKeep={() => setPending(null)}
    />
  ) : null;

  return { run, confirm, problem };
}
