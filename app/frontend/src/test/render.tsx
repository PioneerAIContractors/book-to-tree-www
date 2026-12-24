import { render } from "@testing-library/react";
import { MemoryRouter, useLocation } from "react-router-dom";
import { vi } from "vitest";
import App from "../App";
import { CustomerSessionContext, type SessionState } from "../session";
import { TITLE, UID } from "./fixtures";

/** Where the router is, as a data attribute (never text, so a screen's words stay the screen's). */
export function LocationProbe() {
  const loc = useLocation();
  return <div data-testid="where" data-path={loc.pathname + loc.search + loc.hash} />;
}

export function where(): string {
  return document.querySelector("[data-testid=where]")?.getAttribute("data-path") ?? "";
}

export function renderApp(path: string, opts: { team?: boolean; state?: SessionState } = {}) {
  const state: SessionState = opts.state ?? { status: "open", uid: UID, title: TITLE, team: !!opts.team };
  return render(
    <CustomerSessionContext.Provider value={{ state, setOpen: vi.fn() }}>
      <MemoryRouter initialEntries={[path]}>
        <App />
        <LocationProbe />
      </MemoryRouter>
    </CustomerSessionContext.Provider>,
  );
}
