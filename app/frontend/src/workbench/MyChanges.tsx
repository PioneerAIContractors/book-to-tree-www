/* My changes (spec screen 7): every change, newest first, each with its own Undo, in any order. Our team's read
   "Our team fixed …". A change that could not be made stays in the list and says so. Under them, the owner's
   messages to our team, each with our team's answer once it has one (D31). */
import { useEffect, useState } from "react";
import { api } from "../api";
import {
  CHANGES_FOOT, COULD_NOT_MAKE, EVERY_CHANGE, LOADING, NO_CHANGES_YET, SOMETHING_WRONG, UNDO_ANY, UNDO_ONE, undoneAt,
  YOUR_MESSAGES,
} from "../copy";
import { timeOf } from "../format";
import type { Change, TeamMessage } from "../types";
import { useWorkbench } from "./context";
import MessageList from "./MessageList";
import { useUndo } from "./UndoConfirm";

export default function MyChanges() {
  const { uid, version, team } = useWorkbench();
  const [lines, setLines] = useState<Change[] | null>(null);
  const [messages, setMessages] = useState<TeamMessage[]>([]);
  const [problem, setProblem] = useState(false);
  const undo = useUndo();

  useEffect(() => {
    let live = true;
    api.changes(uid).then(
      (r) => {
        if (!live) return;
        setProblem(false);
        setLines([...r.changes].sort((a, b) => b.seq - a.seq));
      },
      () => {
        if (live) setProblem(true);
      },
    );
    return () => {
      live = false;
    };
  }, [uid, version]);

  // The owner's messages: our team reads them on its own list. A failed read just leaves them out.
  useEffect(() => {
    if (team) return undefined;
    let live = true;
    api.messages(uid).then(
      (r) => {
        if (live) setMessages(r.messages);
      },
      () => {},
    );
    return () => {
      live = false;
    };
  }, [uid, version, team]);

  return (
    <div className="cw-changes">
      <h1>{EVERY_CHANGE}</h1>
      <p className="cw-why">{UNDO_ANY}</p>
      {problem && !lines && <p className="cw-problem" role="alert">{SOMETHING_WRONG}</p>}
      {!problem && !lines && <p className="cw-wait">{LOADING}</p>}
      {lines && (lines.length ? (
        <ul className="cw-change-list">
          {lines.map((c) => (
            <li key={c.seq} className={c.undoneAt ? "cw-undone" : undefined}>
              <span className="cw-change-time">{timeOf(c.at)}</span>
              <span className="cw-change-text">
                <span className="cw-change-label">{c.label}</span>
                {c.undoneAt && <span className="cw-change-note">{undoneAt(timeOf(c.undoneAt))}</span>}
                {c.failed && <span className="cw-change-note cw-bad">{COULD_NOT_MAKE}</span>}
              </span>
              {c.canUndo && (
                <button type="button" className="cw-button cw-button-quiet cw-sm" onClick={() => undo.run(c.seq)}>{UNDO_ONE}</button>
              )}
            </li>
          ))}
        </ul>
      ) : (
        <p className="cw-none">{NO_CHANGES_YET}</p>
      ))}
      {undo.problem && <p className="cw-problem" role="alert">{undo.problem}</p>}
      <p className="cw-foot">{CHANGES_FOOT}</p>
      {messages.length > 0 && (
        <section className="cw-your-messages">
          <h2>{YOUR_MESSAGES}</h2>
          <MessageList uid={uid} messages={messages} />
        </section>
      )}
      {undo.confirm}
    </div>
  );
}
