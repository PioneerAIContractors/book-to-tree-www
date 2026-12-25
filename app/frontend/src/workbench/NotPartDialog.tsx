/* Not part of the family: leave someone the book only mentions out of the tree and the download. They stay in
   the book, and it can be undone. */
import { useState } from "react";
import { ApiError } from "@/ApiError";
import { api } from "../api";
import { keepThem, leaveOut, leaveTitle, NOT_PART_BUTTON, onlyMentions, pronouns, SOMETHING_WRONG } from "../copy";
import type { Person } from "../types";
import Dialog from "./Dialog";
import Quote from "./Quote";
import { useSending } from "./useSending";

interface Props {
  uid: string;
  person: Person;
  onDone(): void;
  onClose(): void;
}

export default function NotPartDialog({ uid, person, onDone, onClose }: Props) {
  const p = pronouns(person.sex);
  const [problem, setProblem] = useState("");
  const { sending, claim, release } = useSending();

  const leave = () => {
    if (!claim()) return;
    api.change(uid, "leave_out", { people: [person.id] }).then(
      () => {
        release();
        onDone();
      },
      (e) => {
        release();
        setProblem(e instanceof ApiError ? e.message : SOMETHING_WRONG);
      },
    );
  };

  return (
    <Dialog title={leaveTitle(person.name)} from={NOT_PART_BUTTON} onClose={onClose}>
      {person.quote && <Quote quote={person.quote} />}
      <p>{onlyMentions(person.quote?.label ?? "", p.him, p.He, p.stays)}</p>
      {problem && <p className="cw-problem" role="alert">{problem}</p>}
      <div className="cw-dialog-actions" aria-busy={sending}>
        <button type="button" className="cw-button" onClick={leave}>{leaveOut(p.him)}</button>
        <button type="button" className="cw-button cw-button-quiet" onClick={onClose}>{keepThem(p.him)}</button>
      </div>
    </Dialog>
  );
}
