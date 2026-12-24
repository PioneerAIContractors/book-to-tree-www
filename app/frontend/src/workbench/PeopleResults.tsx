/* A list of people: rows with one name sit together, under "{n} people called {name}" when there are two or
   more. Each row shows the name, who they are when we know more than the page, and the page they are first on. */
import { pageOf, peopleCalled } from "../copy";
import type { PersonRow } from "../types";

interface Props {
  rows: PersonRow[];
  onPick(id: string): void;
  exclude?: string;
  /** The one row picked, when the list is a choice (Same person as…, Move…). */
  picked?: string;
}

export function groupRows(rows: PersonRow[]): PersonRow[][] {
  const groups: PersonRow[][] = [];
  for (const r of rows) {
    const last = groups[groups.length - 1];
    if (last && last[0].group === r.group) last.push(r);
    else groups.push([r]);
  }
  return groups;
}

export default function PeopleResults({ rows, onPick, exclude, picked }: Props) {
  const groups = groupRows(exclude ? rows.filter((r) => r.id !== exclude) : rows);
  return (
    <ul className="cw-people">
      {groups.map((g) => (
        <li key={g[0].id} className="cw-people-group">
          {g.length > 1 && <p className="cw-people-head">{peopleCalled(g.length, g[0].name)}</p>}
          <ul>
            {g.map((r) => (
              <li key={r.id}>
                <button type="button" className={`cw-person-row${picked === r.id ? " cw-picked" : ""}`}
                  aria-pressed={picked === undefined ? undefined : picked === r.id} onClick={() => onPick(r.id)}>
                  <span className="cw-person-text">
                    <span className="cw-person-name">{r.name}</span>
                    {r.line && <span className="cw-person-line">{r.line}</span>}
                  </span>
                  {r.page && <span className="cw-pg">{pageOf(r.page)}</span>}
                </button>
              </li>
            ))}
          </ul>
        </li>
      ))}
    </ul>
  );
}
