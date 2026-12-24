/* Our team's relatives (D32), from tree review's "Edit relationship…" and "Add father…": change or remove a
   father, a mother, a husband or wife or a child, or add one, picked from the tree or someone new. */
import { useRef, useState } from "react";
import { ApiError } from "@/ApiError";
import { api } from "../api";
import {
  CHANGE, CHILD, childLabel, FATHER, HUSBAND_OR_WIFE, MOTHER, NOT_KNOWN_YET, RELATION_NOUN, REMOVE, SOMEONE_IN_TREE,
  SOMEONE_NEW, SOMETHING_WRONG, spouseLabel, whoIs,
} from "../copy";
import type { Person, Relative } from "../types";
import PersonForm from "./PersonForm";
import PersonPicker from "./PersonPicker";

type Slot = "father" | "mother";
type Role = Slot | "spouse" | "child";

/** Who sits in the father's and the mother's place, by sex; a parent of unknown sex takes the empty one. */
export function slots(parents: Relative[]): { father: string; mother: string } {
  let father = parents.find((r) => r.sex === "M")?.id ?? "";
  let mother = parents.find((r) => r.sex === "F")?.id ?? "";
  for (const r of parents) {
    if (r.id === father || r.id === mother) continue;
    if (!father) father = r.id;
    else if (!mother) mother = r.id;
  }
  return { father, mother };
}

interface Props {
  uid: string;
  person: Person;
  mode: "change" | "add";
  onDone(): void;
}

export default function Relatives({ uid, person, mode, onDone }: Props) {
  const [picking, setPicking] = useState<{ role: Role; id: string } | null>(null);
  const [adding, setAdding] = useState<Role | null>(null);
  const [how, setHow] = useState<"tree" | "new" | null>(null);
  const [problem, setProblem] = useState("");
  const busy = useRef(false);
  const mine = slots(person.parents);
  const pid = person.id;
  const asParent: Slot = person.sex.trim().toUpperCase() === "F" ? "mother" : "father";
  const page = person.quote?.scan ?? person.facts.find((f) => f.page)?.page?.scan ?? "";
  const byId = new Map([...person.parents, ...person.spouses, ...person.children].map((r) => [r.id, r]));

  const send = async (steps: (() => Promise<unknown>)[]) => {
    if (busy.current) return;
    busy.current = true;
    setProblem("");
    try {
      for (const step of steps) await step();
      onDone();
    } catch (e) {
      setProblem(e instanceof ApiError ? e.message : SOMETHING_WRONG);
    } finally {
      busy.current = false;
    }
  };
  const setParents = (child: string, father: string, mother: string) =>
    () => api.change(uid, "set_parents", { children: [child], father, mother });
  const parentsOf = async (id: string) => slots((await api.person(uid, id)).parents);
  const dropChild = (child: string) => async () => {
    const s = await parentsOf(child);
    await setParents(child, s.father === pid ? "" : s.father, s.mother === pid ? "" : s.mother)();
  };
  const takeChild = (child: string) => async () => {
    const s = await parentsOf(child);
    await setParents(child, asParent === "father" ? pid : s.father, asParent === "mother" ? pid : s.mother)();
  };

  const remove = (role: Role, id: string) => send(
    role === "father" ? [setParents(pid, "", mine.mother)]
      : role === "mother" ? [setParents(pid, mine.father, "")]
        : role === "spouse" ? [() => api.change(uid, "remove_marriage", { a: pid, b: id })]
          : [dropChild(id)]);

  const put = (role: Role, old: string, to: string) => send(
    role === "father" ? [setParents(pid, to, mine.mother)]
      : role === "mother" ? [setParents(pid, mine.father, to)]
        : role === "spouse" ? [
          ...(old ? [() => api.change(uid, "remove_marriage", { a: pid, b: old })] : []),
          () => api.change(uid, "set_spouse", { person: pid, spouse: to, date: "", place: "" })]
          : [...(old ? [dropChild(old)] : []), takeChild(to)]);

  const addNew = (role: Role, fields: Record<string, string>) => {
    const link = role === "father" || role === "mother" ? { child: pid }
      : role === "spouse" ? { spouse: pid } : { [asParent]: pid };
    return send([() => api.change(uid, "add_person", { page, fields, ...link })]);
  };

  const noun = (role: Role, sex = "") => (role === "father" ? "father" : role === "mother" ? "mother"
    : RELATION_NOUN[role][sex.trim().toUpperCase()] ?? RELATION_NOUN[role][""]);
  const picker = (role: Role, old: string) => (
    <PersonPicker uid={uid} title={whoIs(person.first, noun(role, byId.get(old)?.sex))} exclude={pid}
      onPick={(to) => {
        setPicking(null);
        void put(role, old, to);
      }} />
  );

  const row = (role: Role, label: string, id: string) => (
    <li key={`${role}-${id || "none"}`}>
      <div className="cw-rel-row">
        <span className="cw-rel-label">{label}</span>
        <span className="cw-rel-name">{id ? byId.get(id)?.name : NOT_KNOWN_YET}</span>
        <button type="button" className="cw-button cw-button-quiet" onClick={() => setPicking({ role, id })}>{CHANGE}</button>
        {id && <button type="button" className="cw-button cw-button-quiet" onClick={() => remove(role, id)}>{REMOVE}</button>}
      </div>
      {picking && picking.role === role && picking.id === id && picker(role, id)}
    </li>
  );

  if (mode === "change") {
    return (
      <div className="cw-relatives">
        <ul className="cw-rel-list">
          {row("father", FATHER, mine.father)}
          {row("mother", MOTHER, mine.mother)}
          {person.spouses.map((r) => row("spouse", spouseLabel(r.sex), r.id))}
          {person.children.map((r) => row("child", childLabel(r.sex), r.id))}
        </ul>
        {problem && <p className="cw-problem" role="alert">{problem}</p>}
      </div>
    );
  }

  const roles: [Role, string][] = [["father", FATHER], ["mother", MOTHER], ["spouse", HUSBAND_OR_WIFE], ["child", CHILD]];
  return (
    <div className="cw-relatives">
      <div className="cw-radios" role="radiogroup">
        {roles.map(([role, label]) => (
          <label key={role}>
            <input type="radio" name="cw-add-role" checked={adding === role} onChange={() => {
              setAdding(role);
              setHow(null);
            }} />
            {label}
          </label>
        ))}
      </div>
      {adding && (
        <div className="cw-dialog-actions">
          <button type="button" className="cw-button cw-button-quiet" aria-pressed={how === "tree"} onClick={() => setHow("tree")}>
            {SOMEONE_IN_TREE}
          </button>
          <button type="button" className="cw-button cw-button-quiet" aria-pressed={how === "new"} onClick={() => setHow("new")}>
            {SOMEONE_NEW}
          </button>
        </div>
      )}
      {adding && how === "tree" && picker(adding, "")}
      {adding && how === "new" && (
        <PersonForm key={adding} uid={uid} page={page} sex={adding === "father" ? "M" : adding === "mother" ? "F" : ""}
          onSave={(fields) => addNew(adding, fields)} />
      )}
      {problem && <p className="cw-problem" role="alert">{problem}</p>}
    </div>
  );
}
