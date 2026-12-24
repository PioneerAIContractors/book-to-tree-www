/* Same person as…: the owner picks who else this person is, and sees both pages before anything changes (the
   spec: "nothing changes until the owner has seen both pages"). */
import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../api";
import { CANCEL, PICK_ONE, SAME_BUTTON, SHOW_BOTH, whoElse } from "../copy";
import type { Person, PersonRow } from "../types";
import Dialog from "./Dialog";
import { FIND_WAIT_MS } from "./FindBox";
import NoMatch from "./NoMatch";
import PeopleResults from "./PeopleResults";

interface Props {
  uid: string;
  person: Person;
  onClose(): void;
}

export default function SamePersonAs({ uid, person, onClose }: Props) {
  const navigate = useNavigate();
  const [q, setQ] = useState(person.first);
  const [rows, setRows] = useState<PersonRow[] | null>(null);
  const [failed, setFailed] = useState(false);
  const [onlyThem, setOnlyThem] = useState(false);
  const [picked, setPicked] = useState("");
  const title = whoElse(person.first);

  useEffect(() => {
    let live = true;
    const t = setTimeout(() => {
      api.search(uid, q.trim(), { offset: 0 }).then(
        (r) => {
          if (!live) return;
          setFailed(false);
          setRows(r.people.filter((x) => x.id !== person.id));
          setOnlyThem(r.people.length > 0);
        },
        () => {
          if (!live) return;
          setRows(null);
          setFailed(true);
        },
      );
    }, FIND_WAIT_MS);
    return () => {
      live = false;
      clearTimeout(t);
    };
  }, [uid, q, person.id]);

  return (
    <Dialog title={title} from={SAME_BUTTON} onClose={onClose} wide>
      <input type="search" className="cw-input cw-wide-input" aria-label={title} value={q}
        onChange={(e) => setQ(e.target.value)} />
      <div className="cw-pick-list">
        {failed && <NoMatch q={q.trim()} failed />}
        {rows && (rows.length ? (
          <PeopleResults rows={rows} onPick={setPicked} exclude={person.id} picked={picked} />
        ) : (
          <NoMatch q={q.trim()} failed={false} onlyThem={onlyThem} />
        ))}
      </div>
      <p>{PICK_ONE}</p>
      <div className="cw-dialog-actions">
        <button type="button" className="cw-button" disabled={!picked}
          onClick={() => navigate(`/books/${uid}/people/${person.id}/same-as/${picked}`)}>
          {SHOW_BOTH}
        </button>
        <button type="button" className="cw-button cw-button-quiet" onClick={onClose}>{CANCEL}</button>
      </div>
    </Dialog>
  );
}
