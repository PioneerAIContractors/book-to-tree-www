/* What a search says when it has no one to list: that it failed, or that no one matches. A failed search must
   never read as one that found no one (the pipeline's docs/console/error-handling.md). */
import { noMatch, SOMETHING_WRONG } from "../copy";

export default function NoMatch({ q, failed }: { q: string; failed: boolean }) {
  return failed
    ? <p className="cw-problem" role="alert">{SOMETHING_WRONG}</p>
    : <p className="cw-none">{noMatch(q)}</p>;
}
