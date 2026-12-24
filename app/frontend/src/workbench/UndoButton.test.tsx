import { fireEvent, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { ApiError } from "@/ApiError";
import { api } from "../api";
import { BUILT, CHANGE, UID, WORKBENCH } from "../test/fixtures";
import { expectOwnerWords } from "../test/ownerWords";
import { renderApp, where } from "../test/render";

beforeEach(() => {
  vi.spyOn(api, "search").mockResolvedValue({ total: 0, people: [], build: BUILT });
});
afterEach(() => vi.restoreAllMocks());

const DEPENDENT = { ...CHANGE, seq: 3, label: "You moved Ada Kemp's place on page 47 to Ann Kemp." };

describe("UndoButton", () => {
  it("Undo's menu names the newest change, and choosing it undoes it", async () => {
    vi.spyOn(api, "workbench").mockResolvedValue(WORKBENCH);
    const undo = vi.spyOn(api, "undo").mockResolvedValue({ undone: [2], build: BUILT });
    const { container } = renderApp(`/books/${UID}`);
    fireEvent.click(await screen.findByRole("button", { name: "\u21b6 Undo" }));
    const item = await screen.findByRole("menuitem", { name: "Undo: You left out Ada Kemp." });
    expect(screen.getByRole("menuitem", { name: "See all my changes" })).toBeInTheDocument();
    expectOwnerWords(container);
    fireEvent.click(item);
    await waitFor(() => expect(undo).toHaveBeenCalledWith(UID, 2, false));
  });

  it("Z undoes the newest change with no menu", async () => {
    vi.spyOn(api, "workbench").mockResolvedValue(WORKBENCH);
    const undo = vi.spyOn(api, "undo").mockResolvedValue({ undone: [2], build: BUILT });
    renderApp(`/books/${UID}`);
    await screen.findByRole("button", { name: "\u21b6 Undo" });
    await waitFor(() => expect(api.workbench).toHaveBeenCalled());
    await new Promise((r) => setTimeout(r, 0));
    fireEvent.keyDown(document.body, { key: "z" });
    await waitFor(() => expect(undo).toHaveBeenCalledWith(UID, 2, false));
    expect(screen.queryByRole("menu")).not.toBeInTheDocument();
  });

  it("says when there is nothing to undo", async () => {
    vi.spyOn(api, "workbench").mockResolvedValue({ undo: null, build: BUILT });
    renderApp(`/books/${UID}`);
    fireEvent.click(await screen.findByRole("button", { name: "\u21b6 Undo" }));
    expect(await screen.findByRole("menuitem", { name: "Nothing to undo yet" })).toBeDisabled();
  });

  it("See all my changes opens My changes", async () => {
    vi.spyOn(api, "workbench").mockResolvedValue(WORKBENCH);
    renderApp(`/books/${UID}`);
    fireEvent.click(await screen.findByRole("button", { name: "\u21b6 Undo" }));
    fireEvent.click(await screen.findByRole("menuitem", { name: "See all my changes" }));
    await waitFor(() => expect(where()).toBe(`/books/${UID}/changes`));
  });

  it("asks first when later changes depend on it, and undoes them all only when told", async () => {
    vi.spyOn(api, "workbench").mockResolvedValue(WORKBENCH);
    const undo = vi.spyOn(api, "undo").mockImplementation((_u, _s, withDependents) => withDependents
      ? Promise.resolve({ undone: [2, 3], build: BUILT })
      : Promise.reject(new ApiError(409, "Undoing this also undoes 1 later change that depends on it.",
        { detail: "x", dependents: [DEPENDENT] })));
    const { container } = renderApp(`/books/${UID}`);
    fireEvent.click(await screen.findByRole("button", { name: "\u21b6 Undo" }));
    fireEvent.click(await screen.findByRole("menuitem", { name: "Undo: You left out Ada Kemp." }));
    expect(await screen.findByText("Undoing this also undoes:")).toBeInTheDocument();
    expect(screen.getByText(DEPENDENT.label)).toBeInTheDocument();
    expectOwnerWords(container);
    expect(undo).not.toHaveBeenCalledWith(UID, 2, true);
    fireEvent.click(screen.getByRole("button", { name: "Undo all 2" }));
    await waitFor(() => expect(undo).toHaveBeenCalledWith(UID, 2, true));
    await waitFor(() => expect(screen.queryByText("Undoing this also undoes:")).not.toBeInTheDocument());
  });

  it("Keep them closes the question and undoes nothing", async () => {
    vi.spyOn(api, "workbench").mockResolvedValue(WORKBENCH);
    const undo = vi.spyOn(api, "undo").mockRejectedValue(
      new ApiError(409, "x", { detail: "x", dependents: [DEPENDENT] }));
    renderApp(`/books/${UID}`);
    fireEvent.click(await screen.findByRole("button", { name: "\u21b6 Undo" }));
    fireEvent.click(await screen.findByRole("menuitem", { name: "Undo: You left out Ada Kemp." }));
    fireEvent.click(await screen.findByRole("button", { name: "Keep them" }));
    expect(screen.queryByText("Undoing this also undoes:")).not.toBeInTheDocument();
    expect(undo).toHaveBeenCalledTimes(1);
  });
});
