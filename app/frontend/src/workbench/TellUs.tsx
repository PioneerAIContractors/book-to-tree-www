/* Tell us: a message to our team, with the person and the page it is about. Our team fixes it, and the fix shows
   in My changes as "Our team fixed …". */
import { useState } from "react";
import { ApiError } from "@/ApiError";
import { api } from "../api";
import {
  CANCEL, CLOSE, SEND, SENT, SOMETHING_WRONG, TELL_US_BUTTON, TELL_US_PLAIN, TELL_US_TITLE, tellUsWith, YOUR_MESSAGE,
} from "../copy";
import Dialog from "./Dialog";
import { useSending } from "./useSending";

interface Props {
  uid: string;
  person?: { id: string; name: string };
  page?: { scan: string; label: string };
  onClose(): void;
}

export default function TellUs({ uid, person, page, onClose }: Props) {
  const [text, setText] = useState("");
  const [sent, setSent] = useState(false);
  const [problem, setProblem] = useState("");
  const { sending, claim, release } = useSending();

  const send = () => {
    if (!claim()) return;
    setProblem("");
    api.message(uid, { text, ...(person ? { person: person.id } : {}), ...(page ? { page: page.scan } : {}) }).then(
      () => {
        release();
        setSent(true);
      },
      (e) => {
        release();
        setProblem(e instanceof ApiError ? e.message : SOMETHING_WRONG);
      },
    );
  };

  return (
    <Dialog title={TELL_US_TITLE} from={TELL_US_BUTTON} onClose={onClose}>
      {sent ? (
        <>
          <p>{SENT}</p>
          <div className="cw-dialog-actions">
            <button type="button" className="cw-button" onClick={onClose}>{CLOSE}</button>
          </div>
        </>
      ) : (
        <>
          <textarea className="cw-input cw-message" aria-label={YOUR_MESSAGE} rows={5} value={text}
            onChange={(e) => setText(e.target.value)} />
          <p>{person || page ? tellUsWith(person?.name ?? "", page?.label ?? "") : TELL_US_PLAIN}</p>
          {problem && <p className="cw-problem" role="alert">{problem}</p>}
          <div className="cw-dialog-actions" aria-busy={sending}>
            <button type="button" className="cw-button" onClick={send}>{SEND}</button>
            <button type="button" className="cw-button cw-button-quiet" onClick={onClose}>{CANCEL}</button>
          </div>
        </>
      )}
    </Dialog>
  );
}
