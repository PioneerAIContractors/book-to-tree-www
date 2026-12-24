/* The frame every screen shares: the wordmark, three tabs (D27), Find a person and Undo on the right, our team's
   strip, and the line that says the tree is updating or could not be. Below 1024 px the screens give way to one
   sentence (the media query in workbench.css; the sentence is always in the page). */
import { Link, Outlet, useLocation, useParams } from "react-router-dom";
import { MY_CHANGES, NARROW, NOT_UPDATED, TAB_BOOK, TAB_DOWNLOAD, TAB_TREE, TEAM_STRIP, UPDATING } from "../copy";
import Wordmark from "../Wordmark";
import { useCustomerSession } from "../session";
import { WorkbenchContext } from "./context";
import FindBox from "./FindBox";
import UndoButton from "./UndoButton";
import { useBuildState } from "./useBuildState";

export default function WorkbenchLayout() {
  const { uid = "" } = useParams();
  const { pathname } = useLocation();
  const { state } = useCustomerSession();
  const { workbench, version, refresh, updating } = useBuildState(uid);
  const title = state.status === "open" ? state.title : "";
  const team = state.status === "open" && state.team;
  const base = `/books/${uid}`;
  const tab = pathname.startsWith(`${base}/book`) ? "book" : pathname.startsWith(`${base}/download`) ? "download" : "tree";
  const tabs = [
    { key: "tree", to: base, label: TAB_TREE },
    { key: "book", to: `${base}/book`, label: TAB_BOOK },
    { key: "download", to: `${base}/download`, label: TAB_DOWNLOAD },
  ];

  return (
    <WorkbenchContext.Provider value={{ uid, title, team, workbench, version, refresh }}>
      <p className="cw-narrow">{NARROW}</p>
      <div className="cw-app">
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
        {team && <p className="cw-team-strip">{TEAM_STRIP}</p>}
        {workbench?.build.error ? (
          <p className="cw-status cw-status-bad">
            {NOT_UPDATED} <Link to={`${base}/changes`}>{MY_CHANGES}</Link>.
          </p>
        ) : updating ? (
          <p className="cw-status">{UPDATING}</p>
        ) : null}
        <main className="cw-main">
          <Outlet />
        </main>
      </div>
    </WorkbenchContext.Provider>
  );
}
