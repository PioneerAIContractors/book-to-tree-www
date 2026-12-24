import { fireEvent, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { api } from "../api";
import type { PageRef, PageView } from "../types";
import { BUILT, ROWS, UID, WORKBENCH } from "../test/fixtures";
import { expectOwnerWords } from "../test/ownerWords";
import { renderApp, where } from "../test/render";

const PAGES: PageRef[] = [{ scan: "033", label: "33" }, { scan: "034", label: "34" }, { scan: "035", label: "35" }];

function view(i: number, over: Partial<PageView> = {}): PageView {
  return {
    scan: PAGES[i].scan, label: PAGES[i].label,
    lines: [`OSCAR FENWICK, born 1801, page ${PAGES[i].label}.`, "He married Eliza Kemp."],
    rows: i === 0 ? ROWS.slice(0, 2) : [],
    prev: PAGES[i - 1] ?? null, next: PAGES[i + 1] ?? null, build: BUILT, ...over,
  };
}

let page: ReturnType<typeof vi.spyOn>;

beforeEach(() => {
  vi.spyOn(api, "workbench").mockResolvedValue(WORKBENCH);
  vi.spyOn(api, "pages").mockResolvedValue({ pages: PAGES, build: BUILT });
  page = vi.spyOn(api, "page").mockImplementation((_u, scan) =>
    Promise.resolve(view(PAGES.findIndex((p) => p.scan === scan))));
});
afterEach(() => vi.restoreAllMocks());

describe("The book", () => {
  it("opens the first page, with its lines and the people on it", async () => {
    const { container } = renderApp(`/books/${UID}/book`);
    expect(await screen.findByText("OSCAR FENWICK, born 1801, page 33.")).toBeInTheDocument();
    expect(page).toHaveBeenCalledWith(UID, "033");
    expect(screen.getByText("People on this page")).toBeInTheDocument();
    expect(screen.getByText("Choose a name to open the person.")).toBeInTheDocument();
    expect(screen.getAllByRole("button", { name: "Open \u203a" })).toHaveLength(2);
    expect(screen.getByRole("textbox", { name: "Page" })).toHaveValue("33");
    expectOwnerWords(container);
  });

  it("names the page and the book in the browser's tab", async () => {
    renderApp(`/books/${UID}/book/034`);
    await screen.findByText("OSCAR FENWICK, born 1801, page 34.");
    await waitFor(() => expect(document.title).toBe("Page 34 \u00b7 The Fenwick Family History \u00b7 book2tree"));
  });

  it("Previous and Next move one page, and are disabled at the ends", async () => {
    renderApp(`/books/${UID}/book/033`);
    await screen.findByText("OSCAR FENWICK, born 1801, page 33.");
    expect(screen.getByRole("button", { name: "\u2039 Previous page" })).toBeDisabled();
    fireEvent.click(screen.getByRole("button", { name: "Next page \u203a" }));
    expect(await screen.findByText("OSCAR FENWICK, born 1801, page 34.")).toBeInTheDocument();
    await waitFor(() => expect(where()).toBe(`/books/${UID}/book/034`));
    fireEvent.click(screen.getByRole("button", { name: "Next page \u203a" }));
    expect(await screen.findByText("OSCAR FENWICK, born 1801, page 35.")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Next page \u203a" })).toBeDisabled();
    fireEvent.click(screen.getByRole("button", { name: "\u2039 Previous page" }));
    await waitFor(() => expect(where()).toBe(`/books/${UID}/book/034`));
  });

  it("the box opens a page by its printed number, and refuses one the book does not have", async () => {
    const { container } = renderApp(`/books/${UID}/book/033`);
    const box = await screen.findByRole("textbox", { name: "Page" });
    await screen.findByText("OSCAR FENWICK, born 1801, page 33.");
    fireEvent.change(box, { target: { value: "34" } });
    fireEvent.keyDown(box, { key: "Enter" });
    expect(await screen.findByText("OSCAR FENWICK, born 1801, page 34.")).toBeInTheDocument();
    await waitFor(() => expect(where()).toBe(`/books/${UID}/book/034`));
    fireEvent.change(box, { target: { value: "999" } });
    fireEvent.keyDown(box, { key: "Enter" });
    expect(await screen.findByText("There is no page 999 in this book.")).toBeInTheDocument();
    await waitFor(() => expect(where()).toBe(`/books/${UID}/book/034`));
    expectOwnerWords(container);
  });

  it("an address with a printed page number opens that page", async () => {
    renderApp(`/books/${UID}/book/35`);
    expect(await screen.findByText("OSCAR FENWICK, born 1801, page 35.")).toBeInTheDocument();
    expect(page).toHaveBeenCalledWith(UID, "035");
    expect(page).not.toHaveBeenCalledWith(UID, "35");
    expect(screen.queryByRole("alert")).not.toBeInTheDocument();
  });

  it("an address for a page the book does not have opens the first page, and says so", async () => {
    const { container } = renderApp(`/books/${UID}/book/999`);
    expect(await screen.findByText("There is no page 999 in this book.")).toBeInTheDocument();
    expect(screen.getByText("OSCAR FENWICK, born 1801, page 33.")).toBeInTheDocument();
    expect(page).not.toHaveBeenCalledWith(UID, "999");
    expect(screen.queryByText("Something went wrong. Please try again.")).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Next page \u203a" }));
    expect(await screen.findByText("OSCAR FENWICK, born 1801, page 34.")).toBeInTheDocument();
    expect(screen.queryByText("There is no page 999 in this book.")).not.toBeInTheDocument();
    expectOwnerWords(container);
  });

  it("says so when the next page cannot be reached, and keeps the page on show", async () => {
    renderApp(`/books/${UID}/book/033`);
    await screen.findByText("OSCAR FENWICK, born 1801, page 33.");
    page.mockRejectedValueOnce(new Error("offline"));
    fireEvent.click(screen.getByRole("button", { name: "Next page \u203a" }));
    expect(await screen.findByText("Something went wrong. Please try again.")).toBeInTheDocument();
    expect(screen.getByText("OSCAR FENWICK, born 1801, page 33.")).toBeInTheDocument();
  });

  it("says so for a page we could not read, and for a page with no one on it", async () => {
    page.mockResolvedValue(view(1, { lines: null }));
    const { container } = renderApp(`/books/${UID}/book/034`);
    expect(await screen.findByText("We could not read this page.")).toBeInTheDocument();
    expect(screen.getByText("We found no one on this page.")).toBeInTheDocument();
    expectOwnerWords(container);
  });

  it("Open opens the person", async () => {
    renderApp(`/books/${UID}/book/033`);
    await screen.findByText("OSCAR FENWICK, born 1801, page 33.");
    fireEvent.click(screen.getAllByRole("button", { name: "Open \u203a" })[1]);
    await waitFor(() => expect(where()).toBe(`/books/${UID}/people/G2`));
  });

  it("the name opens the person too", async () => {
    renderApp(`/books/${UID}/book/033`);
    await screen.findByText("OSCAR FENWICK, born 1801, page 33.");
    fireEvent.click(screen.getAllByRole("button", { name: "Oscar Fenwick" })[0]);
    await waitFor(() => expect(where()).toBe(`/books/${UID}/people/G1`));
  });

  it("the picture link opens the full page in a new tab", async () => {
    renderApp(`/books/${UID}/book/033`);
    const link = await screen.findByRole("link", { name: "See the picture of this page" });
    expect(link).toHaveAttribute("href", `/api/books/${UID}/pages/033/image?variant=full`);
    expect(link).toHaveAttribute("target", "_blank");
    expect(link).toHaveAttribute("rel", "noopener");
  });

  it("has nothing to edit: the page box is its only box", async () => {
    const { container } = renderApp(`/books/${UID}/book/033`);
    await screen.findByText("OSCAR FENWICK, born 1801, page 33.");
    expect(container.querySelector("main")!.querySelectorAll("input, textarea, select, [contenteditable]"))
      .toHaveLength(1);
  });
});
