/* The customer API, one method per route. Same origin, cookie session (D8): every call sends the cookie, and
   every write carries the X-Book2tree header the server requires. */
import { ApiError } from "@/ApiError";
import { SOMETHING_WRONG } from "./copy";
import type {
  AnswerResult, ChangeResult, ChangesList, Compare, CustomerBook, Entries, MessageResult, MessagesList, OpenedBook,
  PageView, PagesIndex, Person, PlacesResult, SearchResult, Together, UndoResult, Workbench,
} from "./types";

const enc = encodeURIComponent;

function query(params: Record<string, string | number | undefined>): string {
  const q = new URLSearchParams();
  for (const [k, v] of Object.entries(params)) if (v !== undefined && v !== "") q.set(k, String(v));
  const s = q.toString();
  return s ? `?${s}` : "";
}

export class CustomerApi {
  private readonly fetchImpl: typeof fetch;

  constructor(fetchImpl?: typeof fetch) {
    this.fetchImpl = fetchImpl ?? ((input, init) => fetch(input, init));
  }

  private async request<T>(method: string, path: string, body?: unknown): Promise<T> {
    const headers: Record<string, string> = {};
    const init: RequestInit = { method, credentials: "same-origin", headers };
    if (method !== "GET") {
      headers["X-Book2tree"] = "1";
      headers["Content-Type"] = "application/json";
      init.body = JSON.stringify(body ?? {});
    }
    const res = await this.fetchImpl(`/api${path}`, init);
    const text = await res.text();
    let data: unknown = null;
    try {
      data = text ? JSON.parse(text) : null;
    } catch {
      data = null; // not JSON (a proxy's page): the status still says what happened
    }
    if (!res.ok) {
      const detail = (data as { detail?: unknown } | null)?.detail;
      throw new ApiError(res.status, typeof detail === "string" ? detail : SOMETHING_WRONG, data);
    }
    return data as T;
  }

  get<T>(path: string): Promise<T> {
    return this.request<T>("GET", path);
  }

  post<T>(path: string, body?: unknown): Promise<T> {
    return this.request<T>("POST", path, body);
  }

  // ── the session ──
  open(key: string) {
    return this.post<OpenedBook>("/open", { key });
  }
  me() {
    return this.get<OpenedBook>("/me");
  }
  close() {
    return this.post<null>("/close");
  }

  // ── reads ──
  book(uid: string) {
    return this.get<CustomerBook>(`/books/${enc(uid)}`);
  }
  workbench(uid: string) {
    return this.get<Workbench>(`/books/${enc(uid)}/workbench`);
  }
  search(uid: string, q: string, { offset = 0 }: { offset?: number } = {}) {
    return this.get<SearchResult>(`/books/${enc(uid)}/search${query({ q, offset })}`);
  }
  person(uid: string, pid: string) {
    return this.get<Person>(`/books/${enc(uid)}/people/${enc(pid)}`);
  }
  entries(uid: string, pid: string) {
    return this.get<Entries>(`/books/${enc(uid)}/people/${enc(pid)}/entries`);
  }
  compare(uid: string, a: string, b: string) {
    return this.get<Compare>(`/books/${enc(uid)}/compare${query({ a, b })}`);
  }
  pages(uid: string) {
    return this.get<PagesIndex>(`/books/${enc(uid)}/pages`);
  }
  page(uid: string, scan: string) {
    return this.get<PageView>(`/books/${enc(uid)}/pages/${enc(scan)}`);
  }
  changes(uid: string) {
    return this.get<ChangesList>(`/books/${enc(uid)}/changes`);
  }
  together(uid: string, { after }: { after?: string } = {}) {
    return this.get<Together>(`/books/${enc(uid)}/together${query({ after })}`);
  }
  places(uid: string, q: string, { offset = 0 }: { offset?: number } = {}) {
    return this.get<PlacesResult>(`/books/${enc(uid)}/places${query({ q, offset })}`);
  }
  messages(uid: string) {
    return this.get<MessagesList>(`/books/${enc(uid)}/messages`);
  }

  // ── writes ──
  change(uid: string, kind: string, params: Record<string, unknown>, item?: string) {
    return this.post<ChangeResult>(`/books/${enc(uid)}/changes`, { kind, params, ...(item ? { item } : {}) });
  }
  undo(uid: string, seq: number, withDependents: boolean) {
    return this.post<UndoResult>(`/books/${enc(uid)}/changes/${seq}/undo`, { withDependents });
  }
  message(uid: string, body: { text: string; person?: string; page?: string }) {
    return this.post<MessageResult>(`/books/${enc(uid)}/messages`, body);
  }
  answer(uid: string, id: string, note: string) {
    return this.post<AnswerResult>(`/books/${enc(uid)}/messages/${enc(id)}/answered`, { note });
  }

  // ── links (no fetch) ──
  imageUrl(uid: string, scan: string, variant: "thumb" | "preview" | "full") {
    return `/api/books/${enc(uid)}/pages/${enc(scan)}/image${query({ variant })}`;
  }
  fileUrl(uid: string) {
    return `/api/books/${enc(uid)}/files/gedcom`;
  }
}

export const api = new CustomerApi();
