/* Someone new, for our team: a name, man or woman, and when and where they were born and died. Only the fields
   filled in are sent. */
import { useState } from "react";
import { FACT_LABEL, MAN, NAME, NOT_KNOWN, SAVE, WHERE, whereOf, WOMAN } from "../copy";

interface Props {
  uid: string;
  page: string;
  onSave(fields: Record<string, string>): void;
  /** The sex a father or a mother already has. */
  sex?: "M" | "F" | "";
}

const SEXES: [string, string][] = [["M", MAN], ["F", WOMAN], ["", NOT_KNOWN]];
const DATES: [string, string][] = [["birth", "born"], ["death", "died"]];

export default function PersonForm({ onSave, sex = "" }: Props) {
  const [values, setValues] = useState<Record<string, string>>({ name: "", sex });
  const set = (k: string, v: string) => setValues((old) => ({ ...old, [k]: v }));
  const save = () => onSave(Object.fromEntries(Object.entries(values)
    .map(([k, v]) => [k, v.trim()] as const).filter(([, v]) => v)));

  return (
    <div className="cw-form">
      <label className="cw-field">
        <span>{NAME}</span>
        <input className="cw-input" value={values.name} onChange={(e) => set("name", e.target.value)} />
      </label>
      <div className="cw-radios" role="radiogroup">
        {SEXES.map(([key, label]) => (
          <label key={key || "none"}>
            <input type="radio" name="cw-new-sex" checked={values.sex === key} onChange={() => set("sex", key)} />
            {label}
          </label>
        ))}
      </div>
      {DATES.map(([field, kind]) => (
        <div className="cw-field-pair" key={field}>
          <label className="cw-field">
            <span>{FACT_LABEL[kind]}</span>
            <input className="cw-input" value={values[`${field}_date`] ?? ""} onChange={(e) => set(`${field}_date`, e.target.value)} />
          </label>
          <label className="cw-field">
            <span>{WHERE}</span>
            <input className="cw-input" aria-label={whereOf(FACT_LABEL[kind])} value={values[`${field}_place`] ?? ""}
              onChange={(e) => set(`${field}_place`, e.target.value)} />
          </label>
        </div>
      ))}
      <div className="cw-dialog-actions">
        <button type="button" className="cw-button" disabled={!values.name.trim()} onClick={save}>{SAVE}</button>
      </div>
    </div>
  );
}
