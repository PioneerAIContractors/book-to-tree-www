/* Numbers and times as the owner reads them. Counters are digits ("2 quick questions"); inside a sentence one to
   ten are words ("seven places"), as `history.number_word` writes them on the server. */

const WORDS = ["one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"];

export function inWords(n: number): string {
  return n >= 1 && n <= 10 && Number.isInteger(n) ? WORDS[n - 1] : String(n);
}

/** When a change was made, in the reader's own time: "10:04 AM" today, "December 17, 10:04 AM" on another day
 *  this year, with the year added before that. */
export function timeOf(iso: string, now: Date = new Date()): string {
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return "";
  const time = d.toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit" });
  if (d.toDateString() === now.toDateString()) return time;
  const year = d.getFullYear() === now.getFullYear() ? {} : { year: "numeric" as const };
  return `${d.toLocaleDateString("en-US", { month: "long", day: "numeric", ...year })}, ${time}`;
}
