/* My tree (spec screen 2), from tree review's people index: one search over the whole tree. No count of
   questions and no Start button (the spec's rule 1): the owner looks up who they came for. */
import { useEffect, useRef, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { api } from "../api";
import {
  CARD_BOOK, CARD_BOOK_TEXT, CARD_DOWNLOAD, CARD_DOWNLOAD_TEXT, CLOSER_LOOK, CLOSER_LOOK_ASK, FIND, HOME_FOOT, SHOW_MORE,
  SOMETHING_WRONG, TREE_READY, TREE_READY_SUB, WHO_LOOKING,
} from "../copy";
import type { PersonRow } from "../types";
import { useWorkbench } from "./context";
import NoMatch from "./NoMatch";
import PeopleResults from "./PeopleResults";

interface Found {
  q: string;
  rows: PersonRow[];
  total: number;
  /** The search failed: it found no one because it could not ask, which NoMatch says (F6). */
  failed: boolean;
}

export default function Home() {
  const { uid, title, version } = useWorkbench();
  const navigate = useNavigate();
  const [q, setQ] = useState("");
  const [asked, setAsked] = useState<string | null>(null);
  const [found, setFound] = useState<Found | null>(null);
  const [moreFailed, setMoreFailed] = useState(false);
  const more = useRef(false);

  // The search asked for, read again whenever the tree may have changed.
  useEffect(() => {
    if (asked === null) return undefined;
    let live = true;
    api.search(uid, asked, { offset: 0 }).then(
      (r) => {
        if (!live) return;
        setMoreFailed(false);
        setFound({ q: asked, rows: r.people, total: r.total, failed: false });
      },
      () => {
        if (!live) return;
        setMoreFailed(false);
        setFound({ q: asked, rows: [], total: 0, failed: true });
      },
    );
    return () => {
      live = false;
    };
  }, [uid, asked, version]);

  const showMore = () => {
    if (!found || more.current) return;
    more.current = true;
    api.search(uid, found.q, { offset: found.rows.length }).then(
      (r) => {
        more.current = false;
        setFound((f) => (f && f.q === found.q ? { ...f, rows: [...f.rows, ...r.people], total: r.total } : f));
      },
      () => {
        more.current = false;
        setMoreFailed(true);
      },
    );
  };

  const submit = () => setAsked(q.trim());

  return (
    <div className="cw-home">
      <p className="cw-home-title cw-mute">{title}</p>
      <h1>{TREE_READY}</h1>
      <p className="cw-why">{TREE_READY_SUB}</p>

      <section className="cw-look">
        <label htmlFor="cw-home-q" className="cw-home-ask">{WHO_LOOKING}</label>
        <div className="cw-sbox">
          <input id="cw-home-q" type="search" value={q} onChange={(e) => setQ(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter") submit();
            }} />
          <button type="button" className="cw-button" onClick={submit}>{FIND}</button>
        </div>
        {found && (
          <div className="cw-results">
            {found.rows.length ? (
              <>
                <PeopleResults rows={found.rows} onPick={(id) => navigate(`/books/${uid}/people/${id}`)} />
                {found.rows.length < found.total && (
                  <button type="button" className="cw-button cw-button-quiet cw-sm" onClick={showMore}>{SHOW_MORE}</button>
                )}
                {moreFailed && <p className="cw-problem" role="alert">{SOMETHING_WRONG}</p>}
              </>
            ) : (
              <NoMatch q={found.q} failed={found.failed} />
            )}
          </div>
        )}
      </section>

      <div className="cw-cards">
        <Link className="cw-card" to={`/books/${uid}/book`}>
          <span className="cw-card-title">{CARD_BOOK}</span>
          <span className="cw-card-text">{CARD_BOOK_TEXT}</span>
        </Link>
        <Link className="cw-card" to={`/books/${uid}/download`}>
          <span className="cw-card-title">{CARD_DOWNLOAD}</span>
          <span className="cw-card-text">{CARD_DOWNLOAD_TEXT}</span>
        </Link>
      </div>

      <footer className="cw-home-foot cw-mute">
        <p>{HOME_FOOT}</p>
        <p>{CLOSER_LOOK_ASK} <Link className="cw-lk" to={`/books/${uid}/together`}>{CLOSER_LOOK}</Link></p>
      </footer>
    </div>
  );
}
