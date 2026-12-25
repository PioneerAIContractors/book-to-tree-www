/* The frame every screen shares: the wordmark, three tabs (D27), Find a person and Undo on the right, our team's
   strip, and the line that says the tree is updating or could not be. The three stay at the top of the window
   as the page scrolls, so a save made far down a page still shows its "Updating your tree…". On a phone the bar
   takes three rows and scrolls away, and the line floats at the foot of the screen instead (workbench.css). */
import { useEffect, useState } from "react";
import { Link, Outlet, useLocation, useParams } from "react-router-dom";
import {
  MY_CHANGES, NOT_UPDATED, TAB_BOOK, TAB_DOWNLOAD, TAB_TREE, TEAM_STRIP, teamMessagesLink, UPDATING, WORDMARK,
} from "../copy";
import Wordmark from "../Wordmark";
import { useCustomerSession } from "../session";
import { WorkbenchContext } from "./context";
import FindBox from "./FindBox";
import UndoButton from "./UndoButton";
import { useScrollMemory } from "./useScrollMemory";
import { useBuildState } from "./useBuildState";

export default function WorkbenchLayout() {
  const { uid = "" } = useParams();
  const { pathname } = useLocation();
  const { state } = useCustomerSession();
  const { workbench, version, refresh, updating } = useBuildState(uid);
  useScrollMemory();
  const title = state.status === "open" ? state.title : "";
  const team = state.status === "open" && state.team;
  const base = `/books/${uid}`;
  // The browser's tab: the screen's own name when it gives one, the book, then the wordmark.
  const [screenName, nameScreen] = useState("");
  const tabTitle = [screenName, title, WORDMARK].filter(Boolean).join(" \u00b7 ");
  useEffect(() => {
    document.title = tabTitle;
  }, [tabTitle]);
  const tab = pathname.startsWith(`${base}/book`) ? "book" : pathname.startsWith(`${base}/download`) ? "download" : "tree";
  const tabs = [
    { key: "tree", to: base, label: TAB_TREE },
    { key: "book", to: `${base}/book`, label: TAB_BOOK },
    { key: "download", to: `${base}/download`, label: TAB_DOWNLOAD },
  ];

  return (
    <WorkbenchContext.Provider value={{ uid, title, team, workbench, version, refresh, nameScreen }}>
      <div className="cw-app">
        <div className="cw-top">
          <header className="cw-bar">
            <span className="cw-wordmark"><Wordmark /></span>
            <nav className="cw-tabs">
              {tabs.map((t) => (
                <Link key={t.key} to={t.to} className="cw-tab" aria-current={tab === t.key ? "page" : undefined}>
                  {t.label}
                </Link>
              ))}
            </nav>
            <div className="cw-bar-right">
              <FindBox />
              <UndoButton />
            </div>
          </header>
          {team && (
            <p className="cw-team-strip">
              {TEAM_STRIP}{" "}
              <Link to={`${base}/messages`}>{teamMessagesLink(workbench?.messages ?? 0)}</Link>
            </p>
          )}
          {/* Always there, so a screen reader hears the line when it comes. */}
          <div role="status">
            {workbench?.build.error ? (
              <p className="cw-status cw-status-bad">
                {NOT_UPDATED} <Link to={`${base}/changes`}>{MY_CHANGES}</Link>.
              </p>
            ) : updating ? (
              <p className="cw-status">{UPDATING}</p>
            ) : null}
          </div>
        </div>
        <main className="cw-main">
          <Outlet />
        </main>
      </div>
    </WorkbenchContext.Provider>
  );
}
