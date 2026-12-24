/* Messages to our team (Tell us, D31), as the owner and our team read them: when each was sent, the person and
   the page it is about (to open), its words, and our team's answer. For our team, each one also has a box to say
   what was done; the owner reads that answer under My changes. */
import { useState } from "react";
import { Link } from "react-router-dom";
import { ApiError } from "@/ApiError";
import { api } from "../api";
import {
  ABOUT, CANCEL, CHANGE_ANSWER, MARK_ANSWERED, ourTeamAnswered, pageOf, SOMETHING_WRONG, WHAT_WE_DID, WITH_OUR_TEAM,
} from "../copy";
import { timeOf } from "../format";
import type { TeamMessage } from "../types";
import { useSending } from "./useSending";

interface Props {
  uid: string;
  messages: TeamMessage[];
  /** Our team's list: every message gets a box to answer it. */
  team?: boolean;
  onAnswered?(m: TeamMessage): void;
}

export default function MessageList({ uid, messages, team = false, onAnswered }: Props) {
  return (
    <ul className="cw-messages">
      {messages.map((m) => (
        <li key={m.id} className="cw-message">
          <p className="cw-message-meta">
            <span>{timeOf(m.at)}</span>
            {(m.person || m.page) && (
              <span>
                {ABOUT}{" "}
                {m.person && (m.person.id
                  ? <Link to={`/books/${uid}/people/${m.person.id}`}>{m.person.name}</Link>
                  : m.person.name)}
                {m.person && m.page && " \u00b7 "}
                {m.page && (m.page.scan
                  ? <Link to={`/books/${uid}/book/${m.page.scan}`}>{pageOf(m.page.label)}</Link>
                  : pageOf(m.page.label))}
              </span>
            )}
          </p>
          <p className="cw-message-text">{m.text}</p>
          {m.answeredAt ? (
            <p className="cw-message-answer">
              <strong>{ourTeamAnswered(timeOf(m.answeredAt))}</strong> {m.note}
            </p>
          ) : (
            !team && <p className="cw-mute">{WITH_OUR_TEAM}</p>
          )}
          {team && <Answer uid={uid} message={m} onAnswered={onAnswered} />}
        </li>
      ))}
    </ul>
  );
}

function Answer({ uid, message, onAnswered }: { uid: string; message: TeamMessage; onAnswered?(m: TeamMessage): void }) {
  const answered = !!message.answeredAt;
  const [open, setOpen] = useState(!answered);
  const [note, setNote] = useState(message.note);
  const [problem, setProblem] = useState("");
  const { sending, claim, release } = useSending();
  const id = `cw-answer-${message.id}`;

  if (!open) {
    return (
      <button type="button" className="cw-button cw-button-quiet cw-sm" onClick={() => setOpen(true)}>
        {CHANGE_ANSWER}
      </button>
    );
  }

  const send = () => {
    if (!claim()) return;
    setProblem("");
    api.answer(uid, message.id, note).then(
      (r) => {
        release();
        if (answered) setOpen(false);
        onAnswered?.(r.message);
      },
      (e) => {
        release();
        setProblem(e instanceof ApiError ? e.message : SOMETHING_WRONG);
      },
    );
  };

  return (
    <div className="cw-answer">
      <label htmlFor={id}>{WHAT_WE_DID}</label>
      <textarea id={id} className="cw-input" rows={2} value={note} onChange={(e) => setNote(e.target.value)} />
      {problem && <p className="cw-problem" role="alert">{problem}</p>}
      <div className="cw-dialog-actions" aria-busy={sending}>
        <button type="button" className="cw-button cw-sm" disabled={!note.trim()} onClick={send}>
          {answered ? CHANGE_ANSWER : MARK_ANSWERED}
        </button>
        {answered && (
          <button type="button" className="cw-button cw-button-quiet cw-sm" onClick={() => {
            setNote(message.note);
            setOpen(false);
          }}>{CANCEL}</button>
        )}
      </div>
    </div>
  );
}
