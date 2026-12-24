/* Pick one person from the tree: a search, the people under it, one click. */
import { useEffect, useState } from "react";
import { api } from "../api";
import { noMatch } from "../copy";
import type { PersonRow } from "../types";
import { FIND_WAIT_MS } from "./FindBox";
import PeopleResults from "./PeopleResults";

interface Props {
  uid: string;
  title: string;
  onPick(id: string): void;
  exclude?: string;
}

export default function PersonPicker({ uid, title, onPick, exclude }: Props) {
  const [q, setQ] = useState("");
  const [found, setFound] = useState<{ q: string; rows: PersonRow[] } | null>(null);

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
          if (live) setFound({ q: needle, rows: r.people });
        },
        () => {
          if (live) setFound({ q: needle, rows: [] });
        },
      );
    }, FIND_WAIT_MS);
    return () => {
      live = false;
      clearTimeout(t);
    };
  }, [uid, q]);

  const rows = found ? found.rows.filter((r) => r.id !== exclude) : [];
  return (
    <div className="cw-picker">
      <label className="cw-field">
        <span>{title}</span>
        <input type="search" className="cw-input" value={q} onChange={(e) => setQ(e.target.value)} autoFocus />
      </label>
      {found && (rows.length ? (
        <div className="cw-pick-list"><PeopleResults rows={rows} onPick={onPick} /></div>
      ) : (
        <p className="cw-none">{noMatch(found.q)}</p>
      ))}
    </div>
  );
}
