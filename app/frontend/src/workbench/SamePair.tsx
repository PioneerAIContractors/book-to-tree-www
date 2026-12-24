/* Two people the owner picked in Same person as…, side by side as a question. Nothing changes until the owner
   answers, and the answer carries no question's key. */
import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { api } from "../api";
import { backTo, LOADING, SOMETHING_WRONG } from "../copy";
import type { Compare } from "../types";
import { useWorkbench } from "./context";
import QuestionCard from "./QuestionCard";

export default function SamePair() {
  const { uid, refresh } = useWorkbench();
  const { pid = "", other = "" } = useParams();
  const navigate = useNavigate();
  const [pair, setPair] = useState<Compare | null>(null);
  const [problem, setProblem] = useState("");

  useEffect(() => {
    let live = true;
    api.compare(uid, pid, other).then(
      (c) => {
        if (live) setPair(c);
      },
      (e) => {
        if (live) setProblem(e instanceof Error && e.message ? e.message : SOMETHING_WRONG);
      },
    );
    return () => {
      live = false;
    };
  }, [uid, pid, other]);

  const person = `/books/${uid}/people/${pid}`;
  if (problem) return <p className="cw-problem" role="alert">{problem}</p>;
  if (!pair) return <p className="cw-wait">{LOADING}</p>;

  return (
    <div className="cw-walk">
      <div className="cw-walk-top">
        <span />
        <Link className="cw-button cw-button-quiet cw-sm" to={person}>{backTo(pair.people[0]?.first ?? "")}</Link>
      </div>
      <QuestionCard uid={uid} item={pair}
        onAnswered={() => {
          refresh();
          navigate(person);
        }}
        onSkip={() => navigate(person)} />
    </div>
  );
}
