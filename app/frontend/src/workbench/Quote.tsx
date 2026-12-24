/* A few lines from the book, with every name it is about marked green. Marks are matched folded, as the server
   finds them ("Jose" marks "José"), as whole words. */
import type { Quote as QuoteData } from "../types";

/** ``text`` lower-cased with its accents dropped, and for each folded code unit the index it came from. */
export function foldWithOrigin(text: string): { folded: string; origin: number[] } {
  let folded = "";
  const origin: number[] = [];
  for (let i = 0; i < text.length; i++) {
    const f = text[i].normalize("NFD").replace(/\p{M}/gu, "").toLowerCase();
    for (let j = 0; j < f.length; j++) {
      folded += f[j];
      origin.push(i);
    }
  }
  return { folded, origin };
}

const fold = (s: string) => foldWithOrigin(s).folded;
const escape = (w: string) => w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");

/** The [start, end) ranges of ``text`` that hold a mark, merged, in order. */
export function markRanges(text: string, marks: string[]): [number, number][] {
  const { folded, origin } = foldWithOrigin(text);
  const found: [number, number][] = [];
  for (const mark of marks) {
    const m = fold(mark).trim();
    if (!m) continue;
    const re = new RegExp(`(?<![\\p{L}\\p{N}_])${escape(m)}(?![\\p{L}\\p{N}_])`, "gu");
    for (const hit of folded.matchAll(re)) {
      const start = hit.index ?? 0;
      found.push([origin[start], origin[start + hit[0].length - 1] + 1]);
    }
  }
  found.sort((a, b) => a[0] - b[0]);
  const merged: [number, number][] = [];
  for (const r of found) {
    const last = merged[merged.length - 1];
    if (last && r[0] <= last[1]) last[1] = Math.max(last[1], r[1]);
    else merged.push([...r]);
  }
  return merged;
}

export default function Quote({ quote }: { quote: QuoteData }) {
  const parts: { text: string; mark: boolean }[] = [];
  let at = 0;
  for (const [s, e] of markRanges(quote.text, quote.marks)) {
    if (s > at) parts.push({ text: quote.text.slice(at, s), mark: false });
    parts.push({ text: quote.text.slice(s, e), mark: true });
    at = e;
  }
  if (at < quote.text.length) parts.push({ text: quote.text.slice(at), mark: false });
  // A page we could not read, or one the name is not found on, gives no lines: no empty paper then.
  if (!quote.text && !quote.caption) return null;
  return (
    <figure className="cw-quote">
      {quote.text && (
        <blockquote>{parts.map((p, i) => (p.mark ? <mark key={i}>{p.text}</mark> : <span key={i}>{p.text}</span>))}</blockquote>
      )}
      {quote.caption && (
        <figcaption>
          <strong>{quote.caption.name}</strong> {quote.caption.line}
        </figcaption>
      )}
    </figure>
  );
}
