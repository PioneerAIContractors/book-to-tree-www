/* Our team's tools on a person (D32), for a team session only: change or add a relative. Separating people is
   How we put people together (screen 8), for our team and the owner alike. */
import { useState } from "react";
import { ADD_RELATIVE, CHANGE_RELATIVE, CLOSE, TEAM_TOOLS } from "../copy";
import type { Person } from "../types";
import Dialog from "./Dialog";
import Relatives from "./Relatives";

interface Props {
  uid: string;
  person: Person;
  onDone(): void;
}

export default function TeamTools({ uid, person, onDone }: Props) {
  const [open, setOpen] = useState<"change" | "add" | null>(null);
  return (
    <section className="cw-team-tools">
      <h3>{TEAM_TOOLS}</h3>
      <div className="cw-three">
        <button type="button" className="cw-button cw-button-quiet" onClick={() => setOpen("change")}>{CHANGE_RELATIVE}</button>
        <button type="button" className="cw-button cw-button-quiet" onClick={() => setOpen("add")}>{ADD_RELATIVE}</button>
      </div>
      {open && (
        <Dialog title={open === "change" ? CHANGE_RELATIVE : ADD_RELATIVE} onClose={() => setOpen(null)} wide>
          <Relatives uid={uid} person={person} mode={open} onDone={() => {
            setOpen(null);
            onDone();
          }} />
          {/* A phone has no Escape key and no space around the tool to tap, so the tool says how to leave it. */}
          <div className="cw-dialog-actions">
            <button type="button" className="cw-button cw-button-quiet" onClick={() => setOpen(null)}>{CLOSE}</button>
          </div>
        </Dialog>
      )}
    </section>
  );
}
