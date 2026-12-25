import { act, fireEvent, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { api } from "../api";
import { BUILT, ROWS, UID, WORKBENCH } from "../test/fixtures";
import { expectOwnerWords } from "../test/ownerWords";
import { renderApp, where } from "../test/render";

beforeEach(() => {
  vi.spyOn(api, "workbench").mockResolvedValue(WORKBENCH);
});
afterEach(() => {
  vi.useRealTimers();
  vi.restoreAllMocks();
});

describe("FindBox", () => {
  it("Find a person waits for typing, then lists people with one name together", async () => {
    const search = vi.spyOn(api, "search").mockResolvedValue({ total: 3, people: ROWS, build: BUILT });
    const { container } = renderApp(`/books/${UID}`);
    const box = await screen.findByPlaceholderText("Find a person\u2026");
    vi.useFakeTimers({ toFake: ["setTimeout", "clearTimeout"] });
    fireEvent.change(box, { target: { value: "G" } });
    fireEvent.change(box, { target: { value: "Gra" } });
    fireEvent.change(box, { target: { value: "Oscar" } });
    await act(() => vi.advanceTimersByTimeAsync(299));
    expect(search).not.toHaveBeenCalled();
    await act(() => vi.advanceTimersByTimeAsync(1));
    expect(search).toHaveBeenCalledTimes(1);
    expect(search).toHaveBeenCalledWith(UID, "Oscar", { offset: 0 });
    vi.useRealTimers();
    expect(await screen.findByText("2 people called Oscar Fenwick")).toBeInTheDocument();
    expect(screen.getAllByText("Oscar Fenwick")).toHaveLength(2);
    expect(screen.getByText("page 244")).toBeInTheDocument();
    expect(screen.getByText("born 1840 \u00b7 child of Oscar Fenwick")).toBeInTheDocument();
    expectOwnerWords(container);
    fireEvent.click(screen.getByText("born 1840 \u00b7 child of Oscar Fenwick"));
    await waitFor(() => expect(where()).toBe(`/books/${UID}/people/G2`));
    expect(screen.queryByText("2 people called Oscar Fenwick")).not.toBeInTheDocument();
  });

  it("/ focuses the box from anywhere, and Escape closes the list", async () => {
    vi.spyOn(api, "search").mockResolvedValue({ total: 3, people: ROWS, build: BUILT });
    renderApp(`/books/${UID}`);
    const box = await screen.findByPlaceholderText("Find a person\u2026");
    fireEvent.keyDown(document.body, { key: "/" });
    expect(document.activeElement).toBe(box);
    fireEvent.change(box, { target: { value: "Oscar" } });
    expect(await screen.findByText("2 people called Oscar Fenwick")).toBeInTheDocument();
    fireEvent.keyDown(box, { key: "Escape" });
    expect(screen.queryByText("2 people called Oscar Fenwick")).not.toBeInTheDocument();
  });

  it("says so when no one matches", async () => {
    vi.spyOn(api, "search").mockResolvedValue({ total: 0, people: [], build: BUILT });
    renderApp(`/books/${UID}`);
    const box = await screen.findByPlaceholderText("Find a person\u2026");
    fireEvent.change(box, { target: { value: "Zebulon" } });
    expect(await screen.findByText("No one in your book matches \u201cZebulon\u201d.")).toBeInTheDocument();
  });

  it("a failed search says so, never that no one matches", async () => {
    vi.spyOn(api, "search").mockRejectedValue(new Error("network"));
    renderApp(`/books/${UID}`);
    fireEvent.change(await screen.findByPlaceholderText("Find a person\u2026"), { target: { value: "Oscar" } });
    expect(await screen.findByRole("alert")).toHaveTextContent("Something went wrong. Please try again.");
    expect(screen.queryByText(/No one in your book matches/)).not.toBeInTheDocument();
  });
});
