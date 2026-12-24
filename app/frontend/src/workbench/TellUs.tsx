/* Tell us: a message to our team, with the person and the page it is about. Our team fixes it, and the fix shows
   in My changes as "Our team fixed …". */
import { useRef, useState } from "react";
import { ApiError } from "@/ApiError";
import { api } from "../api";
import {
  CANCEL, CLOSE, SEND, SENT, SOMETHING_WRONG, TELL_US_BUTTON, TELL_US_PLAIN, TELL_US_TITLE, tellUsWith, YOUR_MESSAGE,
} from "../copy";
import Dialog from "./Dialog";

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
  const busy = useRef(false);

  const send = () => {
    if (busy.current) return;
    busy.current = true;
    setProblem("");
    api.message(uid, { text, ...(person ? { person: person.id } : {}), ...(page ? { page: page.scan } : {}) }).then(
      () => {
        busy.current = false;
        setSent(true);
      },
      (e) => {
        busy.current = false;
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
          <div className="cw-dialog-actions">
            <button type="button" className="cw-button" onClick={send}>{SEND}</button>
            <button type="button" className="cw-button cw-button-quiet" onClick={onClose}>{CANCEL}</button>
          </div>
        </>
      )}
    </Dialog>
  );
}
