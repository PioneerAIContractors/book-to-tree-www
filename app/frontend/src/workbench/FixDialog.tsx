/* Fix a spelling or date: the name, born and died (each with its place), and christened and buried when the
   person has them. Only the fields the owner changed are sent. Under the boxes, the book's line for the box being
   fixed (the spec's "so the owner types what the book says"): a fact's own line, else the person's. */
import { useState } from "react";
import { ApiError } from "@/ApiError";
import { api } from "../api";
import { CANCEL, FACT_LABEL, FIX_BUTTON, fixTitle, NAME, SAVE, SOMETHING_WRONG, THE_BOOK_SAYS, WHERE, whereOf } from "../copy";
import type { Person } from "../types";
import Dialog from "./Dialog";
import Quote from "./Quote";
import { useSending } from "./useSending";

const EVENTS: [string, string][] = [["born", "birth"], ["christened", "christening"], ["died", "death"],
  ["buried", "burial"]];

interface Props {
  uid: string;
  person: Person;
  onDone(): void;
  onClose(): void;
}

export default function FixDialog({ uid, person, onDone, onClose }: Props) {
  const shown = EVENTS.filter(([kind]) => kind === "born" || kind === "died" || person.facts.some((f) => f.kind === kind));
  const start: Record<string, string> = { name: person.name };
  for (const [kind, field] of shown) {
    const f = person.facts.find((x) => x.kind === kind);
    start[`${field}_date`] = f?.date ?? "";
    start[`${field}_place`] = f?.place ?? "";
  }
  const [values, setValues] = useState(start);
  const [fixing, setFixing] = useState("");
  const [problem, setProblem] = useState("");
  const { sending, claim, release } = useSending();
  const set = (k: string, v: string) => setValues((old) => ({ ...old, [k]: v }));

  const save = () => {
    const fields = Object.fromEntries(Object.entries(values)
      .filter(([k, v]) => v.trim() !== (start[k] ?? "").trim()).map(([k, v]) => [k, v.trim()]));
    if (!Object.keys(fields).length) return onClose();
    if (!claim()) return undefined;
    api.change(uid, "edit_person", { person: person.id, fields }).then(
      () => {
        release();
        onDone();
      },
      (e) => {
        release();
        setProblem(e instanceof ApiError ? e.message : SOMETHING_WRONG);
      },
    );
    return undefined;
  };

  const said = (fixing && person.facts.find((f) => f.kind === fixing)?.quote) || person.quote;

  return (
    <Dialog title={fixTitle(person.first)} from={FIX_BUTTON} onClose={onClose}>
      <div className="cw-form">
        <label className="cw-field">
          <span>{NAME}</span>
          <input className="cw-input" value={values.name} onFocus={() => setFixing("")}
            onChange={(e) => set("name", e.target.value)} />
        </label>
        {shown.map(([kind, field]) => (
          <div className="cw-field-pair" key={kind}>
            <label className="cw-field">
              <span>{FACT_LABEL[kind]}</span>
              <input className="cw-input" value={values[`${field}_date`]} onFocus={() => setFixing(kind)}
                onChange={(e) => set(`${field}_date`, e.target.value)} />
            </label>
            <label className="cw-field">
              <span>{WHERE}</span>
              <input className="cw-input" aria-label={whereOf(FACT_LABEL[kind])} value={values[`${field}_place`]}
                onFocus={() => setFixing(kind)} onChange={(e) => set(`${field}_place`, e.target.value)} />
            </label>
          </div>
        ))}
      </div>
      {said && (
        <div className="cw-fix-book">
          <p>{THE_BOOK_SAYS}</p>
          <Quote quote={said} />
        </div>
      )}
      {problem && <p className="cw-problem" role="alert">{problem}</p>}
      <div className="cw-dialog-actions" aria-busy={sending}>
        <button type="button" className="cw-button cw-button-yes" onClick={save}>{SAVE}</button>
        <button type="button" className="cw-button cw-button-quiet" onClick={onClose}>{CANCEL}</button>
      </div>
    </Dialog>
  );
}
