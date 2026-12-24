import { fireEvent, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { api } from "../api";
import { BUILT, UID } from "../test/fixtures";
import { expectOwnerWords } from "../test/ownerWords";
import { ITEM_SAME } from "../test/people";
import { personApi } from "../test/personApi";
import { renderApp, where } from "../test/render";

const PAIR = { ...ITEM_SAME, key: "", kind: "same_person_as", why: "", banner: "", build: BUILT };

afterEach(() => vi.restoreAllMocks());

describe("SamePair", () => {
  it("the pair from Same person as… sends a join with no item key, then opens the person", async () => {
    const { change } = personApi();
    const compare = vi.spyOn(api, "compare").mockResolvedValue(PAIR);
    const { container } = renderApp(`/books/${UID}/people/G1/same-as/G2`);
    expect(await screen.findByRole("heading", { name: "Is this the same person?" })).toBeInTheDocument();
    expect(compare).toHaveBeenCalledWith(UID, "G1", "G2");
    expect(screen.getByRole("link", { name: "\u2039 Back to Oscar" })).toHaveAttribute("href", `/books/${UID}/people/G1`);
    expectOwnerWords(container);
    fireEvent.click(screen.getByRole("button", { name: "Yes, same person" }));
    await waitFor(() => expect(change).toHaveBeenCalledWith(UID, "join", { people: ["G1", "G2"], keep: "G2" }, undefined));
    await waitFor(() => expect(where()).toBe(`/books/${UID}/people/G1`));
  });

  it("No sends not the same, and skip sends nothing", async () => {
    const { change } = personApi();
    vi.spyOn(api, "compare").mockResolvedValue(PAIR);
    const view = renderApp(`/books/${UID}/people/G1/same-as/G2`);
    fireEvent.click(await screen.findByRole("button", { name: "No, two people" }));
    await waitFor(() => expect(change).toHaveBeenCalledWith(UID, "not_same", { a: "G1", b: "G2" }, undefined));
    view.unmount();
    change.mockClear();
    renderApp(`/books/${UID}/people/G1/same-as/G2`);
    fireEvent.click(await screen.findByRole("button", { name: "Not sure, skip" }));
    await waitFor(() => expect(where()).toBe(`/books/${UID}/people/G1`));
    expect(change).not.toHaveBeenCalled();
  });
});
