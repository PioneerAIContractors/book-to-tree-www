/* + Add a place (screen 8): a place from anywhere in the book, moved into this person. Each place shows its line,
   its page, and who it is now part of when that person has other places. The person's own places are left out. */
import { useEffect, useState } from "react";
import { ApiError } from "@/ApiError";
import { api } from "../api";
import { addPlaceHead, CANCEL, moveInto, NO_PLACE_MATCHES, nowPartOf, pageOf, SOMETHING_WRONG } from "../copy";
import type { PersonBrief, Place } from "../types";
import { FIND_WAIT_MS } from "./FindBox";
import Quote from "./Quote";
import { useSending } from "./useSending";

interface Props {
  uid: string;
  person: PersonBrief;
  onDone(): void;
  onCancel(): void;
}

export default function AddPlace({ uid, person, onDone, onCancel }: Props) {
  const [q, setQ] = useState(person.first);
  const [found, setFound] = useState<Place[] | null>(null);
  const [failed, setFailed] = useState(false);
  const [picked, setPicked] = useState<Place | null>(null);
  const [problem, setProblem] = useState("");
  const { sending, claim, release } = useSending();
  const title = addPlaceHead(person.first);
  const needle = q.trim();

  useEffect(() => {
    if (!needle) {
      setFound(null);
      setFailed(false);
      return undefined;
    }
    let live = true;
    const t = setTimeout(() => {
      api.places(uid, needle, { offset: 0 }).then(
        (r) => {
          if (!live) return;
          setFailed(false);
          setFound(r.places.filter((p) => p.person !== person.id));
        },
        () => {
          if (!live) return;
          setFound(null);
          setFailed(true);
        },
      );
    }, FIND_WAIT_MS);
    return () => {
      live = false;
      clearTimeout(t);
    };
  }, [uid, needle, person.id]);

  const add = () => {
    if (!picked || !claim()) return;
    setProblem("");
    api.change(uid, "move_entry", { person: picked.person, entries: [picked.entry], to: person.id }).then(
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

  const places = needle && found ? found : [];
  return (
    <section className="cw-add-place" role="group" aria-label={title}>
      <h3>{title}</h3>
      <input type="search" className="cw-input cw-wide-input" aria-label={title} value={q}
        onChange={(e) => setQ(e.target.value)} />
      {places.length > 0 && (
        <ul className="cw-place-results">
          {places.map((p) => (
            <li key={p.entry}>
              <label className={`cw-place-result${picked?.entry === p.entry ? " cw-picked" : ""}`}>
                <input type="radio" name="cw-add-place" checked={picked?.entry === p.entry}
                  onChange={() => setPicked(p)} />
                <span className="cw-pg">{pageOf(p.label)}</span>
                <Quote quote={p.quote} />
                {p.personPlaces > 1 && <span className="cw-place-now">{nowPartOf(p.personName)}</span>}
              </label>
            </li>
          ))}
        </ul>
      )}
      {needle && failed && <p className="cw-problem" role="alert">{SOMETHING_WRONG}</p>}
      {needle && found && !found.length && <p className="cw-none">{NO_PLACE_MATCHES}</p>}
      <div className="cw-dialog-actions" aria-busy={sending}>
        <button type="button" className="cw-button" disabled={!picked} onClick={add}>{moveInto(person.first)}</button>
        <button type="button" className="cw-button cw-button-quiet" onClick={onCancel}>{CANCEL}</button>
      </div>
      {problem && <p className="cw-problem" role="alert">{problem}</p>}
    </section>
  );
}
