import { act, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { MemoryRouter, useNavigate, type NavigateFunction } from "react-router-dom";
import App from "../App";
import { CustomerSessionContext } from "../session";
import { TITLE, UID } from "../test/fixtures";
import { personApi } from "../test/personApi";

// jsdom lays nothing out: the page's height is `tallest`, and scrollTo stops at it, as a short page does.
let tallest = 10_000;
let grew: (() => void) | null = null;
let go: NavigateFunction = () => {};

function Steer() {
  go = useNavigate();
  return null;
}

function scrolled(y: number) {
  (window as { scrollY: number }).scrollY = y;
  fireEvent.scroll(window);
}

function renderAt(path: string) {
  return render(
    <CustomerSessionContext.Provider value={{ state: { status: "open", uid: UID, title: TITLE, team: false },
      setOpen: vi.fn() }}>
      <MemoryRouter initialEntries={[path]}>
        <App />
        <Steer />
      </MemoryRouter>
    </CustomerSessionContext.Provider>,
  );
}

async function scrollOscarThenOpenEliza() {
  personApi();
  renderAt(`/books/${UID}/people/G1`);
  await screen.findByRole("heading", { name: "Oscar Fenwick" });
  scrolled(800);
  fireEvent.click(screen.getAllByRole("link", { name: "Eliza Kemp" })[0]);
  await screen.findByRole("heading", { name: "Eliza Kemp" });
  scrolled(0);
}

beforeEach(() => {
  sessionStorage.clear();
  tallest = 10_000;
  grew = null;
  scrolled(0);
  vi.spyOn(window, "scrollTo").mockImplementation(((_x: number, y: number) => {
    (window as { scrollY: number }).scrollY = Math.min(y, tallest);
  }) as typeof window.scrollTo);
  vi.stubGlobal("ResizeObserver", class {
    constructor(cb: () => void) {
      grew = cb;
    }
    observe() {}
    disconnect() {
      grew = null;
    }
  });
});
afterEach(() => {
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});

describe("useScrollMemory", () => {
  it("Back returns to where the page was scrolled", async () => {
    await scrollOscarThenOpenEliza();
    act(() => go(-1));
    await screen.findByRole("heading", { name: "Oscar Fenwick" });
    expect(window.scrollTo).toHaveBeenLastCalledWith(0, 800);
    expect(window.scrollY).toBe(800);
  });

  it("a new page opened by a link is not moved", async () => {
    await scrollOscarThenOpenEliza();
    expect(window.scrollTo).not.toHaveBeenCalled();
  });

  it("waits for a short page to grow tall enough, then stops", async () => {
    await scrollOscarThenOpenEliza();
    tallest = 0; // Oscar's page is "Loading…" at first
    act(() => go(-1));
    expect(window.scrollY).toBe(0);
    expect(grew).not.toBeNull();
    tallest = 3000;
    act(() => grew!());
    expect(window.scrollY).toBe(800);
    expect(grew).toBeNull();
  });

  it("stops waiting when the reader scrolls first", async () => {
    await scrollOscarThenOpenEliza();
    tallest = 0;
    act(() => go(-1));
    fireEvent.wheel(window);
    expect(grew).toBeNull();
    await waitFor(() => expect(screen.getByRole("heading", { name: "Oscar Fenwick" })).toBeInTheDocument());
    expect(window.scrollY).toBe(0);
  });
});
