/* Messages from the owner (D31), our team's list of the owner's Tell us messages: those still waiting for an
   answer first, then those answered. Our team makes the fix through this team view, then says what it did;
   the owner reads that under My changes. An owner who comes here reads their own messages, with no boxes. */
import { useEffect, useState } from "react";
import { api } from "../api";
import {
  ANSWERED, LOADING, NO_MESSAGES, NONE_WAITING, SOMETHING_WRONG, TEAM_MESSAGES, TEAM_MESSAGES_SUB, WAITING,
  YOUR_MESSAGES,
} from "../copy";
import type { TeamMessage } from "../types";
import { useWorkbench } from "./context";
import MessageList from "./MessageList";

export default function TeamMessages() {
  const { uid, team, version, refresh } = useWorkbench();
  const [messages, setMessages] = useState<TeamMessage[] | null>(null);
  const [problem, setProblem] = useState(false);

  useEffect(() => {
    let live = true;
    api.messages(uid).then(
      (r) => {
        if (!live) return;
        setProblem(false);
        setMessages(r.messages);
      },
      () => {
        if (live) setProblem(true);
      },
    );
    return () => {
      live = false;
    };
  }, [uid, version]);

  if (problem && !messages) return <p className="cw-problem" role="alert">{SOMETHING_WRONG}</p>;
  if (!messages) return <p className="cw-wait">{LOADING}</p>;

  if (!team) {
    return (
      <div className="cw-changes">
        <h1>{YOUR_MESSAGES}</h1>
        {messages.length ? <MessageList uid={uid} messages={messages} /> : <p className="cw-none">{NO_MESSAGES}</p>}
      </div>
    );
  }

  const answered = (m: TeamMessage) => {
    setMessages((all) => all && all.map((x) => (x.id === m.id ? m : x)));
    refresh();   // the count in the team strip
  };
  const waiting = messages.filter((m) => !m.answeredAt);
  const done = messages.filter((m) => m.answeredAt);

  return (
    <div className="cw-changes">
      <h1>{TEAM_MESSAGES}</h1>
      <p className="cw-why">{TEAM_MESSAGES_SUB}</p>
      {!messages.length ? (
        <p className="cw-none">{NO_MESSAGES}</p>
      ) : (
        <>
          <h2>{WAITING}</h2>
          {waiting.length
            ? <MessageList uid={uid} messages={waiting} team onAnswered={answered} />
            : <p className="cw-none">{NONE_WAITING}</p>}
          {done.length > 0 && (
            <>
              <h2>{ANSWERED}</h2>
              <MessageList uid={uid} messages={done} team onAnswered={answered} />
            </>
          )}
        </>
      )}
    </div>
  );
}
