/* Move… on a place (screen 8), opened under its card's row: the person the place goes to, found anywhere in the
   book, or a new person of its own. The entry of its own on the page comes first and is picked; on the right, the
   line the book gives the person picked; under the buttons, what happens. */
import { useEffect, useState } from "react";
import { ApiError } from "@/ApiError";
import { api } from "../api";
import {
  becomesOwn, becomesPartOf, bookSaysOn, CANCEL, keepsTheOther, MOVE_HERE, moveTheOne, NEW_PERSON, newPersonWhen,
  othersStay, SOMETHING_WRONG, YOU_CAN_UNDO,
} from "../copy";
import { inWords } from "../format";
import type { PersonBrief, PersonRow, Place, Quote as QuoteData } from "../types";
import NoMatch from "./NoMatch";
import PeopleResults from "./PeopleResults";
import Quote from "./Quote";
import { useSearch } from "./useSearch";
import { useSending } from "./useSending";

interface Props {
  uid: string;
  person: PersonBrief;
  place: Place;
  /** How many of the person's places stay with them after this one moves. */
  others: number;
  onDone(): void;
  onCancel(): void;
}

/** `id` "" is a new person of their own. */
type Pick = { id: string; name: string };

function ownFirst(rows: PersonRow[], own: string | undefined): PersonRow[] {
  const i = own ? rows.findIndex((r) => r.id === own) : -1;
  return i <= 0 ? rows : [rows[i], ...rows.slice(0, i), ...rows.slice(i + 1)];
}

export default function MovePlace({ uid, person, place, others, onDone, onCancel }: Props) {
  const own = place.ownEntry;
  const [q, setQ] = useState(own ? own.name : person.first);
  const [picked, setPicked] = useState<Pick | null>(own ? { id: own.id, name: own.name } : null);
  const [quote, setQuote] = useState<{ id: string; quote: QuoteData | null } | null>(null);
  const [problem, setProblem] = useState("");
  const { sending, claim, release } = useSending();
  const found = useSearch(uid, q);
  const title = moveTheOne(person.first, place.label);
  const pickedId = picked?.id;

  useEffect(() => {
    if (!pickedId) return undefined;
    let live = true;
    api.person(uid, pickedId).then(
      (p) => {
        if (live) setQuote({ id: pickedId, quote: p.quote });
      },
      () => {
        if (live) setQuote(null);
      },
    );
    return () => {
      live = false;
    };
  }, [uid, pickedId]);

  const rows = found ? ownFirst(found.rows.filter((r) => r.id !== person.id), own?.id) : [];
  const shown = pickedId === "" ? place.quote : quote && quote.id === pickedId ? quote.quote : null;
  const tail = others >= 2 ? othersStay(inWords(others)) : others === 1 ? keepsTheOther(person.first) : YOU_CAN_UNDO;

  const move = () => {
    if (!picked || !claim()) return;
    setProblem("");
    api.change(uid, "move_entry", { person: person.id, entries: [place.entry], to: picked.id }).then(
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
    <section className="cw-move" role="group" aria-label={title}>
      <h3>{title}</h3>
      <div className="cw-move-cols">
        <div className="cw-move-pick">
          <input type="search" className="cw-input cw-wide-input" aria-label={title} value={q}
            onChange={(e) => setQ(e.target.value)} />
          <div className="cw-pick-list">
            {found && (rows.length ? (
              <PeopleResults rows={rows} picked={pickedId ?? ""}
                onPick={(id) => setPicked({ id, name: rows.find((r) => r.id === id)?.name ?? "" })} />
            ) : (
              <NoMatch q={found.q} failed={found.failed} onlyThem={found.rows.length > 0} />
            ))}
            {others > 0 && (
              <button type="button" className={`cw-new-person${pickedId === "" ? " cw-picked" : ""}`}
                aria-pressed={pickedId === ""} onClick={() => setPicked({ id: "", name: "" })}>
                <span className="cw-person-text">
                  <span className="cw-person-name">{NEW_PERSON}</span>
                  <span className="cw-person-line">{newPersonWhen(person.first)}</span>
                </span>
              </button>
            )}
          </div>
        </div>
        <div className="cw-move-says">
          {shown && (
            <>
              <p className="cw-says-head">{bookSaysOn(shown.label)}</p>
              <Quote quote={shown} />
            </>
          )}
          <div className="cw-dialog-actions" aria-busy={sending}>
            <button type="button" className="cw-button cw-button-yes" disabled={!picked} onClick={move}>{MOVE_HERE}</button>
            <button type="button" className="cw-button cw-button-quiet" onClick={onCancel}>{CANCEL}</button>
          </div>
          {picked && (
            <p className="cw-effect">
              {(picked.id ? becomesPartOf(person.first, picked.name) : becomesOwn(person.first)) + tail}
            </p>
          )}
          {problem && <p className="cw-problem" role="alert">{problem}</p>}
        </div>
      </div>
    </section>
  );
}
