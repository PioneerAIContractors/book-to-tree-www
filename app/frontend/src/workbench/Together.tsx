/* How we put people together (spec screen 8): the people we made from more than one place in the book, most places
   first, and for the open one each place with its line from the book. A place can move to anyone in the book or
   become a person of its own, a place from anywhere can be added, and every change can be undone. It is never the
   first screen and never shows how many people there are (D34). */
import { Fragment, useCallback, useEffect, useRef, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { ApiError } from "@/ApiError";
import { api } from "../api";
import {
  addPlaceTo, ALL_DIFFERENT, CANCEL, foundNowhere, foundOnce, LOADING, LOOK_UP_ANYONE, makeEachOwn,
  MORE_PEOPLE_BELOW, NEXT_PERSON, NO_ONE_TOGETHER, placesCount, PREV_PERSON, pronouns, putTogetherFrom, SHOW_MORE_PEOPLE, SOMETHING_WRONG,
  TOGETHER_LIST_HEAD, YES_ALL_DIFFERENT,
} from "../copy";
import { inWords } from "../format";
import type { Entries, Place, Together as TogetherPage } from "../types";
import AddPlace from "./AddPlace";
import { useWorkbench } from "./context";
import Dialog from "./Dialog";
import MovePlace from "./MovePlace";
import NoMatch from "./NoMatch";
import PeopleResults from "./PeopleResults";
import PlaceCard from "./PlaceCard";
import { TABLET, useMedia } from "./useMedia";
import { useSearch } from "./useSearch";
import { useSending } from "./useSending";

interface Row {
  id: string;
  name: string;
  places: number;
}

const rowsOf = (t: TogetherPage): Row[] => t.people.map((p) => ({ id: p.id, name: p.name, places: p.places.length }));

/** The places in rows as the cards sit on the screen: two to a row, one on a tablet or a phone, so a Move… panel
    opens right under its own card. */
function cardRows(places: Place[], perRow: number): Place[][] {
  const out: Place[][] = [];
  for (let i = 0; i < places.length; i += perRow) out.push(places.slice(i, i + perRow));
  return out;
}

export default function Together() {
  const { pid } = useParams();
  const { uid, version, refresh } = useWorkbench();
  const navigate = useNavigate();
  const [list, setList] = useState<{ rows: Row[]; next: string | null } | null>(null);
  const [listProblem, setListProblem] = useState(false);
  const [entries, setEntries] = useState<Entries | null>(null);
  const [problem, setProblem] = useState("");
  const [changeProblem, setChangeProblem] = useState("");
  const [moving, setMoving] = useState("");
  const [adding, setAdding] = useState(false);
  const [askApart, setAskApart] = useState(false);
  const [q, setQ] = useState("");
  const [seenPid, setSeenPid] = useState(pid);
  const fetching = useRef(false);
  const { sending, claim, release } = useSending();
  const found = useSearch(uid, q);
  const oneToARow = useMedia(TABLET);
  // The list scrolls in its own box, so Previous and Next stay in sight; a line says when people are hidden below.
  const box = useRef<HTMLUListElement>(null);
  const [below, setBelow] = useState(false);
  const look = useCallback(() => {
    const el = box.current;
    setBelow(!!el && el.scrollTop + el.clientHeight < el.scrollHeight - 4);
  }, []);

  if (seenPid !== pid) {
    setSeenPid(pid);
    setMoving("");
    setAdding(false);
    setAskApart(false);
    setChangeProblem("");
  }

  useEffect(() => {
    let live = true;
    api.together(uid).then(
      (t) => {
        if (!live) return;
        setList({ rows: rowsOf(t), next: t.next });
        setListProblem(false);
      },
      () => {
        if (live) setListProblem(true);
      },
    );
    return () => {
      live = false;
    };
  }, [uid, version]);

  useEffect(() => {
    if (!pid && list?.rows.length) navigate(`/books/${uid}/together/${list.rows[0].id}`, { replace: true });
  }, [pid, list, uid, navigate]);

  useEffect(() => {
    if (!pid) return undefined;
    let live = true;
    api.entries(uid, pid).then(
      (e) => {
        if (!live) return;
        setEntries(e);
        setProblem("");
      },
      (e) => {
        if (live) setProblem(e instanceof ApiError ? e.message : SOMETHING_WRONG);
      },
    );
    return () => {
      live = false;
    };
  }, [uid, pid, version]);

  const go = (id: string) => navigate(`/books/${uid}/together/${id}`);
  const rows = list?.rows ?? [];
  const at = rows.findIndex((r) => r.id === pid);
  const prev = at > 0 ? rows[at - 1] : null;
  const canNext = at + 1 < rows.length || !!list?.next;

  useEffect(() => {
    look();
    window.addEventListener("resize", look);
    return () => window.removeEventListener("resize", look);
  }, [look, rows.length]);

  /** The next people of the list, added to it; the whole list after, or null when none came. */
  const more = async (): Promise<Row[] | null> => {
    if (!list?.next || fetching.current) return null;
    fetching.current = true;
    try {
      const t = await api.together(uid, { after: list.next });
      const all = [...list.rows, ...rowsOf(t)];
      setList({ rows: all, next: t.next });
      return all;
    } catch {
      setListProblem(true);
      return null;
    } finally {
      fetching.current = false;
    }
  };

  const next = async () => {
    if (at + 1 < rows.length) {
      go(rows[at + 1].id);
      return;
    }
    const all = await more();
    if (all && at + 1 < all.length) go(all[at + 1].id);
  };

  const changed = () => {
    setMoving("");
    setAdding(false);
    setAskApart(false);
    setChangeProblem("");
    refresh();
  };

  const shown = entries && entries.person.id === pid ? entries : null;

  const apart = () => {
    if (!shown || !claim()) return;
    api.change(uid, "split", { person: shown.person.id, apart: shown.places.slice(1).map((p) => p.entry) }).then(
      () => {
        release();
        changed();
      },
      (e) => {
        release();
        setAskApart(false);
        setChangeProblem(e instanceof ApiError ? e.message : SOMETHING_WRONG);
      },
    );
  };

  return (
    <div className="cw-together">
      <aside className="cw-together-list">
        <h2>{TOGETHER_LIST_HEAD}</h2>
        <input type="search" className="cw-input cw-wide-input" aria-label={LOOK_UP_ANYONE}
          placeholder={LOOK_UP_ANYONE} value={q} onChange={(e) => setQ(e.target.value)} />
        {found && (found.rows.length ? (
          <div className="cw-pick-list">
            <PeopleResults rows={found.rows} onPick={(id) => {
              setQ("");
              go(id);
            }} />
          </div>
        ) : (
          <NoMatch q={found.q} failed={found.failed} />
        ))}
        {listProblem && <p className="cw-problem" role="alert">{SOMETHING_WRONG}</p>}
        {list && !rows.length && <p className="cw-none">{NO_ONE_TOGETHER}</p>}
        <ul className="cw-together-people" ref={box} onScroll={look}>
          {rows.map((r) => (
            <li key={r.id}>
              <button type="button" className="cw-together-row" aria-current={r.id === pid ? "true" : undefined}
                onClick={() => go(r.id)}>
                <span className="cw-person-name">{r.name}</span>
                <span className="cw-person-line">{placesCount(String(r.places))}</span>
              </button>
            </li>
          ))}
        </ul>
        {below && <p className="cw-mute cw-more-below">{MORE_PEOPLE_BELOW}</p>}
        {list?.next && (
          <button type="button" className="cw-button cw-button-quiet cw-sm" onClick={() => void more()}>
            {SHOW_MORE_PEOPLE}
          </button>
        )}
        <div className="cw-together-walk">
          <button type="button" className="cw-button cw-button-quiet cw-sm" disabled={!prev}
            onClick={() => prev && go(prev.id)}>{PREV_PERSON}</button>
          <button type="button" className="cw-button cw-sm" disabled={!canNext}
            onClick={() => void next()}>{NEXT_PERSON}</button>
        </div>
      </aside>
      <section className="cw-together-person">
        {problem && <p className="cw-problem" role="alert">{problem}</p>}
        {!problem && pid && !shown && <p className="cw-wait">{LOADING}</p>}
        {!problem && shown && (() => {
          const n = shown.places.length;
          const first = shown.person.first;
          const him = pronouns(shown.person.sex).him;
          const moved = shown.places.find((p) => p.entry === moving);
          return (
            <>
              <h1>{shown.person.name}</h1>
              <p className="cw-why">
                {n >= 2 ? putTogetherFrom(him, inWords(n)) : n === 1 ? foundOnce(first, him) : foundNowhere(first, him)}
              </p>
              {cardRows(shown.places, oneToARow ? 1 : 2).map((row) => (
                <Fragment key={row[0].entry}>
                  <div className="cw-place-row">
                    {row.map((p) => (
                      <PlaceCard key={p.entry} place={p} moving={p.entry === moving} onMove={() => {
                        setAdding(false);
                        setMoving(p.entry);
                      }} />
                    ))}
                  </div>
                  {moved && row.includes(moved) && (
                    <MovePlace key={moved.entry} uid={uid} person={shown.person} place={moved} others={n - 1}
                      onDone={changed} onCancel={() => setMoving("")} />
                  )}
                </Fragment>
              ))}
              <div className="cw-together-actions">
                <button type="button" className="cw-link-button" onClick={() => {
                  setMoving("");
                  setAdding(true);
                }}>{addPlaceTo(first)}</button>
                {n >= 2 && (
                  <button type="button" className="cw-button cw-button-quiet cw-sm" onClick={() => setAskApart(true)}>
                    {ALL_DIFFERENT}
                  </button>
                )}
              </div>
              {adding && (
                <AddPlace uid={uid} person={shown.person} onDone={changed} onCancel={() => setAdding(false)} />
              )}
              {changeProblem && <p className="cw-problem" role="alert">{changeProblem}</p>}
              {askApart && (
                <Dialog title={ALL_DIFFERENT} onClose={() => setAskApart(false)}>
                  <p>{makeEachOwn(inWords(n))}</p>
                  <div className="cw-dialog-actions" aria-busy={sending}>
                    <button type="button" className="cw-button" onClick={apart}>{YES_ALL_DIFFERENT}</button>
                    <button type="button" className="cw-button cw-button-quiet" onClick={() => setAskApart(false)}>
                      {CANCEL}
                    </button>
                  </div>
                </Dialog>
              )}
            </>
          );
        })()}
      </section>
    </div>
  );
}
