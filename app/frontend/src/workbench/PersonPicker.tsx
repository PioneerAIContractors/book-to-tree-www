/* Pick one person from the tree: a search, the people under it, one click. */
import { useState } from "react";
import NoMatch from "./NoMatch";
import PeopleResults from "./PeopleResults";
import { useSearch } from "./useSearch";

interface Props {
  uid: string;
  title: string;
  onPick(id: string): void;
  exclude?: string;
}

export default function PersonPicker({ uid, title, onPick, exclude }: Props) {
  const [q, setQ] = useState("");
  const found = useSearch(uid, q);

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
        <NoMatch q={found.q} failed={found.failed} onlyThem={found.rows.length > 0} />
      ))}
    </div>
  );
}
