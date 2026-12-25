/* One place in the book a person was put together from (screen 8): its page, its line, who the line says it is,
   and Move…. When someone on the page has an entry of their own under this first name, the card says so. */
import { MOVE, ownEntryHere, pageOf, pronouns } from "../copy";
import type { Place } from "../types";
import Quote from "./Quote";

export default function PlaceCard({ place, moving, onMove }: { place: Place; moving?: boolean; onMove(): void }) {
  return (
    <article className={`cw-place${moving ? " cw-moving" : ""}`}>
      <div className="cw-place-head">
        <span className="cw-pg">{pageOf(place.label)}</span>
        <button type="button" className={`cw-button cw-sm${moving ? "" : " cw-button-quiet"}`} onClick={onMove}>{MOVE}</button>
      </div>
      <Quote quote={place.quote} />
      {place.caption && <p className="cw-place-caption">{place.caption}</p>}
      {place.ownEntry && (
        <p className="cw-place-own">{ownEntryHere(place.ownEntry.name, pronouns(place.ownEntry.sex).his)}</p>
      )}
    </article>
  );
}
