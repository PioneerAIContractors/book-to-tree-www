import Wordmark from "./Wordmark";

/** A page with one sentence on it: opening a book, a link that did not open, the server out of reach. */
export default function Notice({ text }: { text: string }) {
  return (
    <div className="cw-notice">
      <p className="cw-wordmark"><Wordmark /></p>
      <p>{text}</p>
    </div>
  );
}
