import { render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter, Route, Routes, useParams } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";
import { ApiError } from "@/ApiError";
import { api } from "../api";
import { CustomerSessionContext } from "../session";
import { TITLE, UID } from "../test/fixtures";
import { expectOwnerWords } from "../test/ownerWords";
import { LocationProbe, renderApp, where } from "../test/render";
import Open from "./Open";

function Book() {
  return <p>book {useParams().uid}</p>;
}

function renderOpen(path: string) {
  const setOpen = vi.fn();
  const view = render(
    <CustomerSessionContext.Provider value={{ state: { status: "loading" }, setOpen }}>
      <MemoryRouter initialEntries={[path]}>
        <Routes>
          <Route path="/open" element={<Open />} />
          <Route path="/books/:uid" element={<Book />} />
        </Routes>
        <LocationProbe />
      </MemoryRouter>
    </CustomerSessionContext.Provider>,
  );
  return { ...view, setOpen };
}

afterEach(() => vi.restoreAllMocks());

describe("Open", () => {
  it("opens the book once under StrictMode and drops the key from the address", async () => {
    const open = vi.spyOn(api, "open").mockResolvedValue({ uid: UID, title: TITLE, team: false });
    const { setOpen } = renderOpen("/open#abc");
    expect(await screen.findByText(`book ${UID}`)).toBeInTheDocument();
    expect(open).toHaveBeenCalledTimes(1);
    expect(open).toHaveBeenCalledWith("abc");
    expect(setOpen).toHaveBeenCalledWith({ uid: UID, title: TITLE, team: false });
    await waitFor(() => expect(where()).toBe(`/books/${UID}`));
  });

  it("drops the key from the address at once, before the server answers", async () => {
    vi.spyOn(api, "open").mockReturnValue(new Promise(() => {}));
    renderOpen("/open#abc");
    await waitFor(() => expect(where()).toBe("/open"));
  });

  it("shows the refusal from the server", async () => {
    vi.spyOn(api, "open").mockRejectedValue(new ApiError(400, "This link has been replaced. Ask us for the new one."));
    const { container } = renderOpen("/open#old");
    expect(await screen.findByText("This link has been replaced. Ask us for the new one.")).toBeInTheDocument();
    expectOwnerWords(container);
  });

  it("with no key, says to open the book from its link", async () => {
    const open = vi.spyOn(api, "open");
    const { container } = renderOpen("/open");
    expect(await screen.findByText("Open your book from the link we sent you.")).toBeInTheDocument();
    expect(open).not.toHaveBeenCalled();
    expectOwnerWords(container);
  });

  it("a closed session on any other page says the same", async () => {
    renderApp(`/books/${UID}`, { state: { status: "closed" } });
    expect(await screen.findByText("Open your book from the link we sent you.")).toBeInTheDocument();
  });

  it("the front door goes to the open book", async () => {
    vi.spyOn(api, "workbench").mockResolvedValue({ undo: null, build: { building: false, builtThrough: 0, latest: 0, error: "" } });
    vi.spyOn(api, "search").mockResolvedValue({ total: 0, people: [], build: { building: false, builtThrough: 0, latest: 0, error: "" } });
    renderApp("/");
    await waitFor(() => expect(where()).toBe(`/books/${UID}`));
  });
});
