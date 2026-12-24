/* One quick question (spec screen 5): the question, why we ask, the pages side by side, and big answers. Y is the
   first answer, N the second, S skip. "Not sure, skip" sends nothing (D17). */
import { useState } from "react";
import { ApiError } from "@/ApiError";
import { api } from "../api";
import { pageHead, SOMETHING_WRONG } from "../copy";
import type { Item } from "../types";
import { useKeys } from "./keys";
import Quote from "./Quote";
import { useSending } from "./useSending";

const SKIP = "skip";

interface Props {
  uid: string;
  item: Item;
  onAnswered(): void;
  onSkip(): void;
}

/** The change an answer makes; null for an answer that sends nothing. ``answer`` is kept with a question's key. */
export function changeFor(item: Item, answer: string): { kind: string; params: Record<string, unknown> } | null {
  const [a, b] = item.people.map((p) => p.id);
  const keep = item.key ? { answer } : {};
  if (answer === "same") return { kind: "join", params: { people: [a, b], keep: b, ...keep } };
  if (answer === "not_same") return { kind: "not_same", params: { a, b, ...keep } };
  // An only-mentioned question's people are the ones it suggests leaving out (to_check: suggestion.leave).
  if (answer === "leave") return { kind: "leave_out", params: { people: item.people.map((p) => p.id), ...keep } };
  if (answer === "keep") return { kind: "answer", params: { answer: "keep" } };
  return null;
}

export default function QuestionCard({ uid, item, onAnswered, onSkip }: Props) {
  const [problem, setProblem] = useState("");
  const { sending, claim, release } = useSending();
  const real = item.answers.filter((x) => x.key !== SKIP);
  const skip = item.answers.find((x) => x.key === SKIP);

  const answer = (key: string) => {
    if (key === SKIP) return onSkip();
    const c = changeFor(item, key);
    if (!c || !claim()) return undefined;
    setProblem("");
    api.change(uid, c.kind, c.params, item.key || undefined).then(
      () => {
        release();
        onAnswered();
      },
      (e) => {
        release();
        setProblem(e instanceof ApiError ? e.message : SOMETHING_WRONG);
      },
    );
    return undefined;
  };

  const first = () => real[0] && answer(real[0].key);
  const second = () => real[1] && answer(real[1].key);
  useKeys({ y: first, Y: first, n: second, N: second, s: () => answer(SKIP), S: () => answer(SKIP) });

  return (
    <section className="cw-question">
      <h1>{item.question}</h1>
      {item.why && <p className="cw-why">{item.why}</p>}
      <div className={`cw-question-pages${item.quotes.length > 1 ? " cw-two" : ""}`}>
        {item.quotes.map((q, i) => (
          <div key={`${q.scan}-${i}`}>
            <p className="cw-page-head">{pageHead(q.label)}</p>
            <Quote quote={q} />
          </div>
        ))}
      </div>
      <div className="cw-answers" aria-busy={sending}>
        {real.map((x, i) => (
          <button key={x.key} type="button" className={`cw-button cw-big ${i ? "cw-button-quiet" : "cw-button-yes"}`}
            onClick={() => answer(x.key)}>
            {x.label}
          </button>
        ))}
        {skip && (
          <button type="button" className="cw-button cw-big cw-button-quiet" onClick={() => answer(SKIP)}>
            {skip.label}
          </button>
        )}
      </div>
      {item.effect && <p className="cw-effect">{item.effect}</p>}
      {problem && <p className="cw-problem" role="alert">{problem}</p>}
    </section>
  );
}
