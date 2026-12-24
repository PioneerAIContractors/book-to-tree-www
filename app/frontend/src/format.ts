/* Numbers and times as the owner reads them. Counters are digits ("2 quick questions"); inside a sentence one to
   ten are words ("seven places"), as `history.number_word` writes them on the server. */

const WORDS = ["one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"];

export function inWords(n: number): string {
  return n >= 1 && n <= 10 && Number.isInteger(n) ? WORDS[n - 1] : String(n);
}
