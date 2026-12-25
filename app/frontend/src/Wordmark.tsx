/* The wordmark as the public site sets it: "book2tree", its 2 in terracotta (the .cw-wordmark span rule). Its text
   is still the one word. */
import { WORDMARK_PARTS } from "./copy";

export default function Wordmark() {
  const [book, two, tree] = WORDMARK_PARTS;
  return <>{book}<span>{two}</span>{tree}</>;
}
