/* The book (spec screen 6), from extraction review's page workspace, for reading only: the page's lines on the
   left, the people we found on it on the right. Nothing on it edits anything. */
import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { api } from "../api";
import {
  CHOOSE_A_NAME, LOADING, NEXT_PAGE, NO_ONE_ON_PAGE, noSuchPage, OPEN_PERSON, PAGE, pageHead, PEOPLE_ON_PAGE, PREV_PAGE,
  SEE_PICTURE, SOMETHING_WRONG, UNREAD_PAGE,
} from "../copy";
import type { PageRef, PageView } from "../types";
import { useScreenName, useWorkbench } from "./context";

/** The page an address asks for: a page by its own name, or by its printed number typed by hand; the first page
 *  when it asks for none. `lost` is what it asked for when the book has no such page; the first page shows, and
 *  says so. */
function pageFor(pages: PageRef[], asked: string | undefined): { scan?: string; lost: string } {
  if (!asked) return { scan: pages[0]?.scan, lost: "" };
  if (pages.some((p) => p.scan === asked)) return { scan: asked, lost: "" };
  const printed = pages.find((p) => p.label === asked);
  return printed ? { scan: printed.scan, lost: "" } : { scan: pages[0]?.scan, lost: asked };
}

export default function TheBook() {
  const { uid, version } = useWorkbench();
  const { scan: asked } = useParams();
  const navigate = useNavigate();
  const [pages, setPages] = useState<PageRef[] | null>(null);
  const [view, setView] = useState<PageView | null>(null);
  useScreenName(view ? pageHead(view.label) : undefined);
  const [problem, setProblem] = useState(false);
  // The page waits for the list, so an address the book has no page for never asks for one.
  const { scan, lost } = pages ? pageFor(pages, asked) : { scan: undefined, lost: "" };

  useEffect(() => {
    let live = true;
    api.pages(uid).then(
      (r) => {
        if (live) setPages(r.pages);
      },
      () => {
        if (live) setProblem(true);
      },
    );
    return () => {
      live = false;
    };
  }, [uid, version]);

  useEffect(() => {
    if (!scan) return undefined;
    let live = true;
    api.page(uid, scan).then(
      (v) => {
        if (!live) return;
        setProblem(false);
        setView(v);
      },
      () => {
        if (live) setProblem(true);
      },
    );
    return () => {
      live = false;
    };
  }, [uid, scan, version]);

  // The box shows the page on screen; typing in it is a draft until Enter. Re-seeded in render when the page
  // changes, so no frame pairs the new page with the old draft.
  const label = view?.label ?? "";
  const [draft, setDraft] = useState(label);
  const [seen, setSeen] = useState(label);
  const [miss, setMiss] = useState("");
  if (label !== seen) {
    setSeen(label);
    setDraft(label);
    setMiss("");
  }

  const go = (to: PageRef | null) => to && navigate(`/books/${uid}/book/${to.scan}`);
  const jump = () => {
    const want = draft.trim();
    const hit = pages?.find((p) => p.label === want);
    if (hit) go(hit);
    else setMiss(want);
  };
  const openPerson = (id: string) => navigate(`/books/${uid}/people/${id}`);

  if (problem && !view) return <p className="cw-problem" role="alert">{SOMETHING_WRONG}</p>;
  if (!view) return <p className="cw-wait">{LOADING}</p>;

  return (
    <div className="cw-book">
      <section className="cw-book-left">
        <div className="cw-book-top">
          <button type="button" className="cw-button cw-button-quiet cw-sm" disabled={!view.prev} onClick={() => go(view.prev)}>
            {PREV_PAGE}
          </button>
          <span className="cw-book-page">
            <label htmlFor="cw-page-box" className="cw-book-page-label">{PAGE}</label>
            <input id="cw-page-box" type="text" inputMode="numeric" className="cw-page-box" value={draft}
              onChange={(e) => setDraft(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter") jump();
              }} />
          </span>
          <button type="button" className="cw-button cw-button-quiet cw-sm" disabled={!view.next} onClick={() => go(view.next)}>
            {NEXT_PAGE}
          </button>
          {(miss || lost) && <p className="cw-problem" role="alert">{noSuchPage(miss || lost)}</p>}
          {problem && <p className="cw-problem" role="alert">{SOMETHING_WRONG}</p>}
        </div>
        <div className="cw-printed">
          {view.lines ? view.lines.map((line, i) => <p key={i}>{line}</p>) : <p className="cw-none">{UNREAD_PAGE}</p>}
        </div>
        <a href={api.imageUrl(uid, view.scan, "full")} target="_blank" rel="noopener">{SEE_PICTURE}</a>
      </section>

      <section className="cw-book-right">
        <h2>{PEOPLE_ON_PAGE}</h2>
        <p className="cw-mute">{CHOOSE_A_NAME}</p>
        {view.rows.length ? (
          <ul className="cw-on-page">
            {view.rows.map((r) => (
              <li key={r.id}>
                <span className="cw-person-text">
                  <button type="button" className="cw-link-button cw-person-name" onClick={() => openPerson(r.id)}>
                    {r.name}
                  </button>
                  {r.line && <span className="cw-person-line">{r.line}</span>}
                </span>
                <button type="button" className="cw-link-button cw-open" onClick={() => openPerson(r.id)}>
                  {OPEN_PERSON}
                </button>
              </li>
            ))}
          </ul>
        ) : (
          <p className="cw-none">{NO_ONE_ON_PAGE}</p>
        )}
      </section>
    </div>
  );
}
