import { fireEvent, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { api } from "../api";
import type { PersonRow } from "../types";
import { BUILT, ROWS, TITLE, UID, WORKBENCH } from "../test/fixtures";
import { expectOwnerWords } from "../test/ownerWords";
import { renderApp, where } from "../test/render";

beforeEach(() => {
  vi.spyOn(api, "workbench").mockResolvedValue(WORKBENCH);
});
afterEach(() => vi.restoreAllMocks());

async function find(q: string, how: "button" | "enter" = "button") {
  const box = await screen.findByRole("searchbox", { name: "Who are you looking for?" });
  fireEvent.change(box, { target: { value: q } });
  if (how === "button") fireEvent.click(screen.getByRole("button", { name: "Find" }));
  else fireEvent.keyDown(box, { key: "Enter" });
}

describe("Home", () => {
  it("reads as the spec: the title, the tree is ready, everyone is in it", async () => {
    const { container } = renderApp(`/books/${UID}`);
    expect(await screen.findByRole("heading", { name: "Your family tree is ready" })).toBeInTheDocument();
    expect(screen.getByText(TITLE)).toBeInTheDocument();
    expect(screen.getByText("Everyone in your book is in it, put into families and checked by our team."))
      .toBeInTheDocument();
    expect(screen.getByText("See a mistake? Open the person and fix it. You don't need to check everything."))
      .toBeInTheDocument();
    expectOwnerWords(container);
  });

  it("finds people, and people with one name sit together", async () => {
    const search = vi.spyOn(api, "search").mockResolvedValue({ total: 3, people: ROWS, build: BUILT });
    const { container } = renderApp(`/books/${UID}`);
    await find("Oscar Fen");
    expect(await screen.findByText("2 people called Oscar Fenwick")).toBeInTheDocument();
    expect(search).toHaveBeenCalledWith(UID, "Oscar Fen", { offset: 0 });
    const main = container.querySelector("main")!;
    expect(main.textContent).toContain("child of Abraham Fenwick");
    expect(main.textContent).toContain("child of Oscar Fenwick");
    expectOwnerWords(container);
  });

  it("Enter does what Find does", async () => {
    const search = vi.spyOn(api, "search").mockResolvedValue({ total: 3, people: ROWS, build: BUILT });
    renderApp(`/books/${UID}`);
    await find("Oscar", "enter");
    await waitFor(() => expect(search).toHaveBeenCalledWith(UID, "Oscar", { offset: 0 }));
  });

  it("a row opens the person", async () => {
    vi.spyOn(api, "search").mockResolvedValue({ total: 3, people: ROWS, build: BUILT });
    renderApp(`/books/${UID}`);
    await find("Oscar");
    fireEvent.click(await screen.findByText("born 1850 \u00b7 married to Eliza Kemp"));
    await waitFor(() => expect(where()).toBe(`/books/${UID}/people/GL`));
  });

  it("says so when no one matches", async () => {
    vi.spyOn(api, "search").mockResolvedValue({ total: 0, people: [], build: BUILT });
    const { container } = renderApp(`/books/${UID}`);
    await find("Zebulon");
    expect(await screen.findByText("No one in your book matches \u201cZebulon\u201d.")).toBeInTheDocument();
    expectOwnerWords(container);
  });

  it("a failed search says so, never that no one matches", async () => {
    const search = vi.spyOn(api, "search").mockResolvedValue({ total: 0, people: [], build: BUILT });
    const { container } = renderApp(`/books/${UID}`);
    await find("Zebulon");
    expect(await screen.findByText("No one in your book matches \u201cZebulon\u201d.")).toBeInTheDocument();
    search.mockRejectedValue(new Error("offline"));
    await find("Oscar");
    expect(await screen.findByRole("alert")).toHaveTextContent("Something went wrong. Please try again.");
    expect(container.textContent).not.toContain("No one in your book matches");
    expectOwnerWords(container);
  });

  it("shows 50 at a time, with Show more while there are more", async () => {
    const many: PersonRow[] = Array.from({ length: 50 }, (_, i) => (
      { id: `P${i}`, name: `Person ${i}`, line: `page ${i + 1}`, page: String(i + 1), group: `person ${i}` }));
    const last: PersonRow = { id: "P50", name: "Zed Last", line: "page 99", page: "99", group: "zed last" };
    const search = vi.spyOn(api, "search").mockImplementation((_u, _q, { offset = 0 } = {}) =>
      Promise.resolve({ total: 51, people: offset ? [last] : many, build: BUILT }));
    renderApp(`/books/${UID}`);
    await find("");
    fireEvent.click(await screen.findByRole("button", { name: "Show more" }));
    expect(await screen.findByText("Zed Last")).toBeInTheDocument();
    expect(search).toHaveBeenCalledWith(UID, "", { offset: 50 });
    expect(screen.getByText("Person 0")).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "Show more" })).not.toBeInTheDocument();
  });

  it("the two cards open The book and Download, and the closer look opens how we put people together", async () => {
    renderApp(`/books/${UID}`);
    expect(await screen.findByText("Turn the pages, and see who we found on each one.")).toBeInTheDocument();
    expect(screen.getByText("One file for your family tree program.")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: /Read the book/ })).toHaveAttribute("href", `/books/${UID}/book`);
    expect(screen.getByRole("link", { name: /Download your tree/ })).toHaveAttribute("href", `/books/${UID}/download`);
    const closer = screen.getByRole("link", { name: "See how we put people together \u203a" });
    expect(closer).toHaveAttribute("href", `/books/${UID}/together`);
    expect(closer.closest("p")!.textContent).toBe("Want a closer look? See how we put people together \u203a");
  });

  it("holds no number of questions and no Start button", async () => {
    const { container } = renderApp(`/books/${UID}`);
    await screen.findByRole("heading", { name: "Your family tree is ready" });
    const main = container.querySelector("main")!;
    expect(main.textContent).not.toMatch(/question/i);
    expect(main.textContent).not.toMatch(/\d/);
    expect(screen.queryByRole("button", { name: /start/i })).not.toBeInTheDocument();
  });
});
