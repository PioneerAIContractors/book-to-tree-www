/* A person (spec screens 3 and 4), from tree review's person page: the facts, the family, where the book says it,
   and three buttons. Questions about this family show as a banner the owner can ignore. */
import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { api } from "../api";
import {
  AND, ANSWER_THEM, childLabel, FACT_LABEL, FIX_BUTTON, fromPage, LOADING, leftOutLine, NOT_GIVEN, NOT_KNOWN_YET,
  NOT_PART_BUTTON, noNamePrinted, PARENTS, pageOf, pronouns, putBack, questionsCount, RELATION_NOUN, SAME_BUTTON,
  SEE_WHOLE_PAGE, seePlaces, SOMETHING_ELSE, SOMETHING_WRONG, spouseLabel, TELL_US_BUTTON, WORKED_OUT,
} from "../copy";
import { inWords } from "../format";
import type { Fact, Person as PersonData, Relative } from "../types";
import { useScreenName, useWorkbench } from "./context";
import FixDialog from "./FixDialog";
import NotPartDialog from "./NotPartDialog";
import Quote from "./Quote";
import SamePersonAs from "./SamePersonAs";
import TeamTools from "./TeamTools";
import TellUs from "./TellUs";
import { useUndo } from "./UndoConfirm";

type Open = "fix" | "same" | "notPart" | "tell" | null;

function factText(f: Fact): string {
  const when = f.date || (f.kind === "born" ? NOT_GIVEN : "");
  const rest = [when, f.place].filter(Boolean).join(" \u00b7 ");
  if (f.kind !== "married") return rest;
  return [f.spouse, rest].filter(Boolean).join(", ");
}

function RelativeName({ uid, r, role }: { uid: string; r: Relative; role: "parent" | "spouse" | "child" }) {
  if (!r.printed) {
    const nouns = RELATION_NOUN[role];
    return <span className="cw-unnamed">{noNamePrinted(nouns[r.sex.trim().toUpperCase()] ?? nouns[""])}</span>;
  }
  return (
    <span>
      <Link to={`/books/${uid}/people/${r.id}`}>{r.name}</Link>
      {r.workedOut && <span className="cw-worked"> {WORKED_OUT}</span>}
    </span>
  );
}

function joined(items: JSX.Element[], word: string) {
  return items.flatMap((el, i) => (i ? [<span key={`s${i}`}>{word}</span>, el] : [el]));
}

export default function Person() {
  const { uid, version, refresh, team } = useWorkbench();
  const { pid = "" } = useParams();
  const navigate = useNavigate();
  const [person, setPerson] = useState<PersonData | null>(null);
  const [problem, setProblem] = useState("");
  const [open, setOpen] = useState<Open>(null);
  const undo = useUndo();
  useScreenName(person && person.id === pid ? person.name : undefined);

  useEffect(() => {
    let live = true;
    api.person(uid, pid).then(
      (p) => {
        if (!live) return;
        setProblem("");
        setPerson(p);
      },
      (e) => {
        if (live) setProblem(e instanceof Error && e.message ? e.message : SOMETHING_WRONG);
      },
    );
    return () => {
      live = false;
    };
  }, [uid, pid, version]);

  if (problem && (!person || person.id !== pid)) return <p className="cw-problem" role="alert">{problem}</p>;
  if (!person || person.id !== pid) return <p className="cw-wait">{LOADING}</p>;

  const p = pronouns(person.sex);
  const items = person.questions.items;
  const parents = [...person.parents].sort((a, b) => (a.sex === "M" ? -1 : b.sex === "M" ? 1 : 0));
  const done = () => {
    setOpen(null);
    refresh();
  };

  return (
    <div className="cw-person">
      {items.length > 0 && (
        <div className="cw-banner">
          <span className="cw-qi" aria-hidden="true">?</span>
          <p><strong>{questionsCount(items.length)}</strong>{items[0].banner && ` \u00b7 ${items[0].banner}`}</p>
          <button type="button" className="cw-button cw-sm"
            onClick={() => navigate(`/books/${uid}/people/${person.id}/questions/1`)}>
            {ANSWER_THEM}
          </button>
        </div>
      )}

      <div className="cw-person-grid">
        <div className="cw-person-main">
          <h1>{person.name}</h1>
          {person.life && <p className="cw-life">{person.life}</p>}

          {person.leftOut !== null && (
            <div className="cw-left-out">
              <p>{leftOutLine(person.first)}</p>
              <button type="button" className="cw-button cw-button-quiet" onClick={() => undo.run(person.leftOut!)}>
                {putBack(p.him)}
              </button>
              {undo.problem && <p className="cw-problem" role="alert">{undo.problem}</p>}
            </div>
          )}

          <table className="cw-facts">
            <tbody>
              {person.facts.map((f, i) => (
                <tr key={i}>
                  <th scope="row">{FACT_LABEL[f.kind] ?? f.kind}</th>
                  <td className={f.date || f.kind !== "born" ? undefined : "cw-not-given"}>{factText(f)}</td>
                  <td>{f.page && <Link className="cw-pg" to={`/books/${uid}/book/${f.page.scan}`}>{pageOf(f.page.label)}</Link>}</td>
                </tr>
              ))}
            </tbody>
          </table>

          <table className="cw-family">
            <tbody>
              <tr>
                <th scope="row">{PARENTS}</th>
                <td>{parents.length
                  ? joined(parents.map((r) => <RelativeName key={r.id} uid={uid} r={r} role="parent" />), ` ${AND} `)
                  : <span className="cw-not-known">{NOT_KNOWN_YET}</span>}</td>
              </tr>
              {person.spouses.map((r) => (
                <tr key={r.id}>
                  <th scope="row">{spouseLabel(r.sex)}</th>
                  <td><RelativeName uid={uid} r={r} role="spouse" /></td>
                </tr>
              ))}
              {person.children.length > 0 && (
                <tr>
                  <th scope="row">{childLabel(...person.children.map((c) => c.sex))}</th>
                  <td>{joined(person.children.map((r) => <RelativeName key={r.id} uid={uid} r={r} role="child" />), ", ")}</td>
                </tr>
              )}
            </tbody>
          </table>

          <div className="cw-three">
            <button type="button" className="cw-button cw-button-quiet" onClick={() => setOpen("fix")}>{FIX_BUTTON}</button>
            <button type="button" className="cw-button cw-button-quiet" onClick={() => setOpen("same")}>{SAME_BUTTON}</button>
            <button type="button" className="cw-button cw-button-quiet" onClick={() => setOpen("notPart")}>{NOT_PART_BUTTON}</button>
          </div>
          <p className="cw-tell">
            {SOMETHING_ELSE}{" "}
            <button type="button" className="cw-link-button" onClick={() => setOpen("tell")}>{TELL_US_BUTTON}</button>
          </p>

          {team && <TeamTools uid={uid} person={person} onDone={refresh} />}

          {person.entries >= 2 && (
            <p className="cw-places-link">
              <Link to={`/books/${uid}/together/${person.id}`}>{seePlaces(inWords(person.entries), person.first)}</Link>
            </p>
          )}
        </div>

        {person.quote && (
          <aside className="cw-person-book">
            <p className="cw-mute">{fromPage(person.quote.label)}</p>
            <Quote quote={person.quote} />
            <p><Link className="cw-lk" to={`/books/${uid}/book/${person.quote.scan}`}>{SEE_WHOLE_PAGE}</Link></p>
          </aside>
        )}
      </div>

      {open === "fix" && <FixDialog uid={uid} person={person} onDone={done} onClose={() => setOpen(null)} />}
      {open === "same" && <SamePersonAs uid={uid} person={person} onClose={() => setOpen(null)} />}
      {open === "notPart" && <NotPartDialog uid={uid} person={person} onDone={done} onClose={() => setOpen(null)} />}
      {open === "tell" && (
        <TellUs uid={uid} person={{ id: person.id, name: person.name }}
          page={person.quote ? { scan: person.quote.scan, label: person.quote.label } : undefined}
          onClose={() => setOpen(null)} />
      )}
      {undo.confirm}
    </div>
  );
}
