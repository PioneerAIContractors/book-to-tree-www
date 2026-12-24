import { act, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { api } from "../api";
import type { Workbench } from "../types";
import { BUILT, UID, WORKBENCH } from "../test/fixtures";
import { expectOwnerWords } from "../test/ownerWords";
import { renderApp } from "../test/render";

const EMPTY = { total: 0, people: [], build: BUILT };

beforeEach(() => {
  vi.spyOn(api, "search").mockResolvedValue(EMPTY);
});
afterEach(() => {
  vi.useRealTimers();
  vi.restoreAllMocks();
});

describe("WorkbenchLayout", () => {
  it("has three tabs: My tree, The book, Download", async () => {
    vi.spyOn(api, "workbench").mockResolvedValue(WORKBENCH);
    const { container } = renderApp(`/books/${UID}`);
    const tabs = await screen.findAllByRole("link", { name: /^(My tree|The book|Download)$/ });
    expect(tabs.map((t) => [t.textContent, t.getAttribute("href")])).toEqual([
      ["My tree", `/books/${UID}`], ["The book", `/books/${UID}/book`], ["Download", `/books/${UID}/download`]]);
    expect(screen.getByText("My tree")).toHaveAttribute("aria-current", "page");
    const mark = container.querySelector(".cw-wordmark")!;
    expect(mark.textContent).toBe("book2tree");
    expect(mark.querySelector("span")!.textContent).toBe("2");
    expect(screen.getByPlaceholderText("Find a person…")).toBeInTheDocument();
    // Every screen works on a phone or a tablet too: nothing asks for a computer.
    expect(container.textContent).not.toMatch(/open this on a computer/);
    expectOwnerWords(container);
  });

  it("shows the team strip only for a team session", async () => {
    vi.spyOn(api, "workbench").mockResolvedValue(WORKBENCH);
    const strip = "Team view. What you change here shows to the owner as \u201cOur team fixed \u2026\u201d.";
    const owner = renderApp(`/books/${UID}`);
    await screen.findByText("My tree");
    expect(screen.queryByText(strip)).not.toBeInTheDocument();
    owner.unmount();
    const { container } = renderApp(`/books/${UID}`, { team: true });
    expect(await screen.findByText(strip)).toBeInTheDocument();
    expectOwnerWords(container);
  });

  it("shows Updating your tree while builtThrough is behind latest", async () => {
    vi.spyOn(api, "workbench").mockResolvedValue({ undo: null, build: { ...BUILT, builtThrough: 1 } });
    const { container } = renderApp(`/books/${UID}`);
    expect(await screen.findByText("Updating your tree\u2026")).toBeInTheDocument();
    expectOwnerWords(container);
  });

  it("puts the updating line in a status region, at the top with the bar", async () => {
    vi.spyOn(api, "workbench").mockResolvedValue({ undo: null, build: { ...BUILT, builtThrough: 1 } });
    const { container } = renderApp(`/books/${UID}`);
    const line = await screen.findByText("Updating your tree\u2026");
    expect(screen.getByRole("status")).toContainElement(line);
    expect(line.closest(".cw-top")).toContainElement(container.querySelector(".cw-bar"));
  });

  it("says nothing about updating when the tree is current", async () => {
    const wb = vi.spyOn(api, "workbench").mockResolvedValue(WORKBENCH);
    renderApp(`/books/${UID}`);
    await waitFor(() => expect(wb).toHaveBeenCalled());
    await screen.findByText("My tree");
    expect(screen.queryByText("Updating your tree\u2026")).not.toBeInTheDocument();
    // The region waits, empty, so a screen reader hears the line when it comes.
    expect(screen.getByRole("status")).toBeEmptyDOMElement();
  });

  it("asks again every 2 seconds while updating, then stops", async () => {
    // Fake timers starve findBy*/waitFor (they wait on setTimeout too), so this test flushes and reads directly.
    vi.useFakeTimers({ toFake: ["setTimeout", "clearTimeout"] });
    const busy: Workbench = { undo: null, build: { ...BUILT, building: true, builtThrough: 1 } };
    let answer = busy;
    const wb = vi.spyOn(api, "workbench").mockImplementation(() => Promise.resolve(answer));
    renderApp(`/books/${UID}`);
    await act(() => vi.advanceTimersByTimeAsync(0));
    expect(screen.getByText("Updating your tree\u2026")).toBeInTheDocument();
    const before = wb.mock.calls.length;
    answer = WORKBENCH;
    await act(() => vi.advanceTimersByTimeAsync(1999));
    expect(wb.mock.calls.length).toBe(before);
    await act(() => vi.advanceTimersByTimeAsync(1));
    expect(wb.mock.calls.length).toBe(before + 1);
    expect(screen.queryByText("Updating your tree\u2026")).not.toBeInTheDocument();
    const after = wb.mock.calls.length;
    await act(() => vi.advanceTimersByTimeAsync(6000));
    expect(wb.mock.calls.length).toBe(after);
  });

  it("says when the tree could not be updated, with a way to My changes", async () => {
    vi.spyOn(api, "workbench").mockResolvedValue({ undo: null, build: { ...BUILT, builtThrough: 1, error: "exit 1" } });
    const { container } = renderApp(`/books/${UID}`);
    const line = await screen.findByText(/We could not update your tree\./);
    expect(line.textContent).toBe("We could not update your tree. Your last changes are listed in My changes.");
    expect(screen.getByRole("link", { name: "My changes" })).toHaveAttribute("href", `/books/${UID}/changes`);
    expect(screen.queryByText("Updating your tree\u2026")).not.toBeInTheDocument();
    expectOwnerWords(container);
  });
});
