import { fireEvent, screen, waitFor, within } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { ApiError } from "@/ApiError";
import { api } from "../api";
import type { Change } from "../types";
import { ANSWERED_MESSAGE, BUILT, CHANGE, UID, WAITING_MESSAGE, WORKBENCH } from "../test/fixtures";
import { expectOwnerWords } from "../test/ownerWords";
import { renderApp } from "../test/render";
import { timeOf } from "../format";

const now = new Date();
const today = now.toISOString();
const lastWeek = new Date(now.getTime() - 7 * 86400_000).toISOString();

const TEAM: Change = { ...CHANGE, seq: 5, author: "team", kind: "edit_person", at: today,
  label: "Our team fixed Oscar Fenwick's birth date to 1801 (page 47)." };
const NEWER: Change = { ...CHANGE, seq: 6, kind: "join", at: today, label: "You said Oscar and Oscar Fenwick are one person." };
const UNDONE: Change = { ...CHANGE, seq: 3, at: lastWeek, undoneAt: today, canUndo: false,
  label: "You left out Ada Kemp." };
const FAILED: Change = { ...CHANGE, seq: 2, at: lastWeek, failed: true, canUndo: false,
  label: "You moved Ann Kemp's place on page 50 to Oscar Fenwick." };

beforeEach(() => {
  vi.spyOn(api, "workbench").mockResolvedValue(WORKBENCH);
  vi.spyOn(api, "search").mockResolvedValue({ total: 0, people: [], build: BUILT });
  vi.spyOn(api, "changes").mockResolvedValue({ changes: [NEWER, TEAM, UNDONE, FAILED], build: BUILT });
  vi.spyOn(api, "messages").mockResolvedValue({ messages: [], build: BUILT });
});
afterEach(() => vi.restoreAllMocks());

const rowOf = (label: string) => screen.getByText(label).closest("li")!;

describe("MyChanges", () => {
  it("lists every change, newest first, with our team's in its own words", async () => {
    const { container } = renderApp(`/books/${UID}/changes`);
    expect(await screen.findByRole("heading", { name: "Every change to your tree" })).toBeInTheDocument();
    expect(screen.getByText("Undo any of them, in any order.")).toBeInTheDocument();
    await screen.findByText(NEWER.label);
    const labels = [...container.querySelectorAll(".cw-change-label")].map((e) => e.textContent);
    expect(labels).toEqual([NEWER.label, TEAM.label, UNDONE.label, FAILED.label]);
    expect(within(rowOf(TEAM.label)).getByRole("button", { name: "Undo" })).toBeInTheDocument();
    expect(screen.getByText("The Undo button at the top of every screen takes back the last change. "
      + "This list is for anything older.")).toBeInTheDocument();
    expectOwnerWords(container);
  });

  it("shows the time, with the date when it is not today", async () => {
    renderApp(`/books/${UID}/changes`);
    await screen.findByText(TEAM.label);
    expect(rowOf(TEAM.label).textContent).toContain(timeOf(today, now));
    expect(timeOf(today, now)).not.toMatch(/,/);
    expect(timeOf(lastWeek, now)).toMatch(/,/);
    expect(rowOf(FAILED.label).textContent).toContain(timeOf(lastWeek, now));
  });

  it("an undone row shows when it was undone, and a failed one says it could not be made", async () => {
    renderApp(`/books/${UID}/changes`);
    await screen.findByText(UNDONE.label);
    expect(rowOf(UNDONE.label).textContent).toContain(`Undone at ${timeOf(today, now)}`);
    expect(within(rowOf(UNDONE.label)).queryByRole("button", { name: "Undo" })).not.toBeInTheDocument();
    expect(rowOf(FAILED.label).textContent).toContain("This change could not be made.");
  });

  it("asks before undoing later changes that depend on it", async () => {
    const undo = vi.spyOn(api, "undo").mockImplementation((_u, _s, withDependents) => withDependents
      ? Promise.resolve({ undone: [5, 6], build: BUILT })
      : Promise.reject(new ApiError(409, "x", { detail: "x", dependents: [NEWER] })));
    const { container } = renderApp(`/books/${UID}/changes`);
    await screen.findByText(TEAM.label);
    fireEvent.click(within(rowOf(TEAM.label)).getByRole("button", { name: "Undo" }));
    const confirm = await screen.findByRole("dialog", { name: "Undoing this also undoes:" });
    expect(within(confirm).getByText(NEWER.label)).toBeInTheDocument();
    expectOwnerWords(container);
    expect(undo).toHaveBeenCalledWith(UID, 5, false);
    expect(undo).not.toHaveBeenCalledWith(UID, 5, true);
    fireEvent.click(within(confirm).getByRole("button", { name: "Undo all 2" }));
    await waitFor(() => expect(undo).toHaveBeenCalledWith(UID, 5, true));
  });

  it("lists the owner's messages to our team, each with our team's answer once it has one", async () => {
    vi.mocked(api.messages).mockResolvedValue({ messages: [WAITING_MESSAGE, ANSWERED_MESSAGE], build: BUILT });
    const { container } = renderApp(`/books/${UID}/changes`);
    expect(await screen.findByRole("heading", { name: "Your messages to our team" })).toBeInTheDocument();
    expect(within(rowOf(WAITING_MESSAGE.text)).getByText("Our team has it.")).toBeInTheDocument();
    expect(rowOf(ANSWERED_MESSAGE.text).textContent).toContain("Our team answered");
    expect(rowOf(ANSWERED_MESSAGE.text).textContent).toContain(ANSWERED_MESSAGE.note);
    expect(screen.queryByRole("textbox")).not.toBeInTheDocument();
    expectOwnerWords(container);
  });

  it("has no messages heading when the owner has sent none, and leaves them to our team's own list", async () => {
    renderApp(`/books/${UID}/changes`);
    await screen.findByText(NEWER.label);
    expect(screen.queryByText("Your messages to our team")).not.toBeInTheDocument();
    vi.mocked(api.messages).mockClear();
    renderApp(`/books/${UID}/changes`, { team: true });
    await waitFor(() => expect(screen.getAllByText(NEWER.label).length).toBe(2));
    expect(api.messages).not.toHaveBeenCalled();
  });
});
