/* Who is looking (D8, D32): `api.me()` once, then open, closed, or the server out of reach. Opening a book from
   its link sets the session at once, so a late "not signed in" from that first ask never closes it again. */
import { createContext, useCallback, useContext, useEffect, useRef, useState, type ReactNode } from "react";
import { ApiError } from "@/ApiError";
import { api } from "./api";
import type { OpenedBook } from "./types";

export type SessionState =
  | { status: "loading" }
  | { status: "open"; uid: string; title: string; team: boolean }
  | { status: "closed" }
  | { status: "failed" };

interface SessionValue {
  state: SessionState;
  setOpen(book: OpenedBook): void;
}

export const CustomerSessionContext = createContext<SessionValue | null>(null);

export function CustomerSessionProvider({ children }: { children: ReactNode }) {
  const [state, setState] = useState<SessionState>({ status: "loading" });
  const asked = useRef(false);
  const opened = useRef(false);

  useEffect(() => {
    if (asked.current) return;
    asked.current = true;
    api.me().then(
      (b) => {
        if (!opened.current) setState({ status: "open", uid: b.uid, title: b.title, team: b.team });
      },
      (e) => {
        if (opened.current) return;
        const signedOut = e instanceof ApiError && e.status >= 400 && e.status < 500;
        setState({ status: signedOut ? "closed" : "failed" });
      },
    );
  }, []);

  const setOpen = useCallback((b: OpenedBook) => {
    opened.current = true;
    setState({ status: "open", uid: b.uid, title: b.title, team: b.team });
  }, []);

  return <CustomerSessionContext.Provider value={{ state, setOpen }}>{children}</CustomerSessionContext.Provider>;
}

export function useCustomerSession(): SessionValue {
  const v = useContext(CustomerSessionContext);
  if (!v) throw new Error("useCustomerSession outside CustomerSessionProvider");
  return v;
}
