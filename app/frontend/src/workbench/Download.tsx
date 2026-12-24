/* Download (spec screen 7): one file with everyone in the book, the tip, and what may still be wrong. Other files
   and choices are in More tools. */
import { useState } from "react";
import { api } from "../api";
import {
  DOWNLOAD_BUTTON, DOWNLOAD_SUB, DOWNLOAD_TITLE, DOWNLOAD_UNDER, FOUND_ONE, GOOD_TO_KNOW, MAY_STILL_BE, MISTAKES,
  TELL_US_LINK, TIP, TIP_TEXT,
} from "../copy";
import { useWorkbench } from "./context";
import TellUs from "./TellUs";

export default function Download() {
  const { uid } = useWorkbench();
  const [telling, setTelling] = useState(false);
  return (
    <div className="cw-download">
      <div>
        <h1>{DOWNLOAD_TITLE}</h1>
        <p className="cw-why">{DOWNLOAD_SUB}</p>
        <a className="cw-button cw-big" href={api.fileUrl(uid)} download>{DOWNLOAD_BUTTON}</a>
        <p className="cw-mute cw-download-under">{DOWNLOAD_UNDER}</p>
        <p className="cw-tip"><strong>{TIP}</strong> {TIP_TEXT}</p>
      </div>
      <section className="cw-good-to-know">
        <h2>{GOOD_TO_KNOW}</h2>
        <p>{MAY_STILL_BE}</p>
        <ul>
          {MISTAKES.map((m) => <li key={m}>{m}</li>)}
        </ul>
        <p>
          {FOUND_ONE}{" "}
          <button type="button" className="cw-link-button" onClick={() => setTelling(true)}>{TELL_US_LINK}</button>.
        </p>
      </section>
      {telling && <TellUs uid={uid} onClose={() => setTelling(false)} />}
    </div>
  );
}
