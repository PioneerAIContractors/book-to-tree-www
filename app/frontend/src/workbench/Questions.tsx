/* The quick questions about one family, one at a time. The questions are read once when the walk starts and
   kept for it, so answering one never renumbers the rest. */
import { useEffect, useState } from "react";
import { Link, Navigate, useNavigate, useParams } from "react-router-dom";
import { api } from "../api";
import { backTo, LOADING, questionTop, SOMETHING_WRONG } from "../copy";
import type { Item } from "../types";
import { useWorkbench } from "./context";
import QuestionCard from "./QuestionCard";

interface Walk {
  pid: string;
  first: string;
  about: string;
  items: Item[];
}

export default function Questions() {
  const { uid, refresh } = useWorkbench();
  const { pid = "", n = "1" } = useParams();
  const navigate = useNavigate();
  const [walk, setWalk] = useState<Walk | null>(null);
  const [problem, setProblem] = useState(false);

  useEffect(() => {
    let live = true;
    api.person(uid, pid).then(
      (p) => {
        if (live) setWalk({ pid, first: p.first, about: p.questions.about, items: p.questions.items });
      },
      () => {
        if (live) setProblem(true);
      },
    );
    return () => {
      live = false;
    };
    // The walk is read once for this person, not again when the tree changes under it.
  }, [uid, pid]);

  const person = `/books/${uid}/people/${pid}`;
  if (problem && !walk) return <p className="cw-problem" role="alert">{SOMETHING_WRONG}</p>;
  if (!walk || walk.pid !== pid) return <p className="cw-wait">{LOADING}</p>;
  const at = Number.parseInt(n, 10);
  if (!(at >= 1 && at <= walk.items.length)) return <Navigate to={person} replace />;

  const next = () => navigate(at < walk.items.length ? `${person}/questions/${at + 1}` : person);

  return (
    <div className="cw-walk">
      <div className="cw-walk-top">
        <span>{questionTop(at, walk.items.length, walk.about)}</span>
        <Link className="cw-button cw-button-quiet cw-sm" to={person}>{backTo(walk.first)}</Link>
      </div>
      <QuestionCard key={walk.items[at - 1].key} uid={uid} item={walk.items[at - 1]}
        onAnswered={() => {
          refresh();
          next();
        }}
        onSkip={next} />
    </div>
  );
}
