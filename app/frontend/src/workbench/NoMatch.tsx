/* What a search says when it has no one to list: that it failed, or that no one matches. A failed search must
   never read as one that found no one (the pipeline's docs/console/error-handling.md). A list that leaves out the
   person it is about says "no one else" when they were its only match, since they plainly are in the book. */
import { noMatch, noOtherMatch, SOMETHING_WRONG } from "../copy";

export default function NoMatch({ q, failed, onlyThem = false }: { q: string; failed: boolean; onlyThem?: boolean }) {
  return failed
    ? <p className="cw-problem" role="alert">{SOMETHING_WRONG}</p>
    : <p className="cw-none">{(onlyThem ? noOtherMatch : noMatch)(q)}</p>;
}
