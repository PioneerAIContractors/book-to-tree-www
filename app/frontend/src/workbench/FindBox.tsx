/* "Find a person…" in the bar of every screen: one search 300 ms after the last key, the people in a list under
   the box. "/" puts the cursor in it from anywhere; Escape closes the list. */
import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../api";
import { FIND_PLACEHOLDER, noMatch } from "../copy";
import type { PersonRow } from "../types";
import { useWorkbench } from "./context";
import { useKeys } from "./keys";
import PeopleResults from "./PeopleResults";

export const FIND_WAIT_MS = 300;

export default function FindBox() {
  const { uid } = useWorkbench();
  const navigate = useNavigate();
  const [q, setQ] = useState("");
  const [found, setFound] = useState<{ q: string; rows: PersonRow[] } | null>(null);
  const [open, setOpen] = useState(false);
  const box = useRef<HTMLInputElement>(null);

  useKeys({ "/": () => box.current?.focus() });

  useEffect(() => {
    const needle = q.trim();
    if (!needle) {
      setFound(null);
      return undefined;
    }
    let live = true;
    const t = setTimeout(() => {
      api.search(uid, needle, { offset: 0 }).then(
        (r) => {
          if (!live) return;
          setFound({ q: needle, rows: r.people });
          setOpen(true);
        },
        () => {
          if (live) setFound(null);
        },
      );
    }, FIND_WAIT_MS);
    return () => {
      live = false;
      clearTimeout(t);
    };
  }, [q, uid]);

  const pick = (id: string) => {
    setOpen(false);
    setQ("");
    navigate(`/books/${uid}/people/${id}`);
  };

  return (
    <div className="cw-find">
      <input
        ref={box}
        type="search"
        className="cw-find-box"
        placeholder={FIND_PLACEHOLDER}
        aria-label={FIND_PLACEHOLDER}
        value={q}
        onChange={(e) => setQ(e.target.value)}
        onFocus={() => found && setOpen(true)}
        onKeyDown={(e) => {
          if (e.key === "Escape") setOpen(false);
        }}
      />
      {open && found && (
        <div className="cw-find-list">
          {found.rows.length ? (
            <PeopleResults rows={found.rows} onPick={pick} />
          ) : (
            <p className="cw-find-none">{noMatch(found.q)}</p>
          )}
        </div>
      )}
    </div>
  );
}
