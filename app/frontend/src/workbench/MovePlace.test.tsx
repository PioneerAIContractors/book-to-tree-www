import { fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { ApiError } from "@/ApiError";
import { BUILT, ROWS, UID } from "../test/fixtures";
import { expectOwnerWords } from "../test/ownerWords";
import { place } from "../test/people";
import { HOLLIS_LINE, ENTRIES, J244, quoteText, togetherApi } from "../test/together";
import type { Place } from "../types";
import MovePlace from "./MovePlace";

afterEach(() => vi.restoreAllMocks());

function open(p: Place = J244, others = 6) {
  const onDone = vi.fn();
  const onCancel = vi.fn();
  const view = render(<MovePlace uid={UID} person={ENTRIES.JASPER.person} place={p} others={others} onDone={onDone}
    onCancel={onCancel} />);
  return { ...view, onDone, onCancel };
}
const names = () => [...document.querySelectorAll(".cw-person-row .cw-person-name")].map((e) => e.textContent);

describe("MovePlace", () => {
  it("opens with the own entry's name in the box, that person first and picked, and Jasper left out", async () => {
    const { search, person } = togetherApi();
    const { container } = open();
    expect(screen.getByRole("group", { name: "Move the Jasper on page 244 to\u2026" })).toBeInTheDocument();
    expect(screen.getByRole("searchbox")).toHaveValue("Jasper Reed Hollis");
    await waitFor(() => expect(search).toHaveBeenCalledWith(UID, "Jasper Reed Hollis", { offset: 0 }));
    await waitFor(() => expect(names()).toEqual(["Jasper Reed Hollis", "Jasper Otis Hollis"]));
    expect(screen.getByText("Jasper Reed Hollis", { selector: ".cw-person-name" }).closest("button"))
      .toHaveAttribute("aria-pressed", "true");
    const last = screen.getByRole("button", { name: /A new person of their own/ });
    expect(last.textContent).toContain("if this Jasper is no one else in the book");
    await waitFor(() => expect(person).toHaveBeenCalledWith(UID, "HOLLIS"));
    expect(screen.getByText("The book says, on page 244:")).toBeInTheDocument();
    expect(await screen.findByText(quoteText(HOLLIS_LINE))).toBeInTheDocument();
    expect(screen.getByText("This Jasper becomes part of Jasper Reed Hollis, and the other six places stay "
      + "together. You can undo it.")).toBeInTheDocument();
    expectOwnerWords(container);
  });

  it("Move here sends the place to the person picked", async () => {
    const { change } = togetherApi();
    const { onDone } = open();
    await waitFor(() => expect(names()[0]).toBe("Jasper Reed Hollis"));
    fireEvent.click(screen.getByText("Jasper Otis Hollis"));
    expect(screen.getByText("This Jasper becomes part of Jasper Otis Hollis, and the other six places stay "
      + "together. You can undo it.")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Move here" }));
    await waitFor(() => expect(change).toHaveBeenCalledWith(UID, "move_entry",
      { person: "JASPER", entries: ["J244"], to: "WA" }));
    expect(onDone).toHaveBeenCalled();
  });

  it("A new person of their own sends no one, and shows the place's own line", async () => {
    const { change } = togetherApi();
    open();
    await waitFor(() => expect(names()[0]).toBe("Jasper Reed Hollis"));
    fireEvent.click(screen.getByRole("button", { name: /A new person of their own/ }));
    expect(screen.getByText(quoteText(J244.quote.text))).toBeInTheDocument();
    expect(screen.getByText("This Jasper becomes a person of their own, and the other six places stay together. "
      + "You can undo it.")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Move here" }));
    await waitFor(() => expect(change).toHaveBeenCalledWith(UID, "move_entry",
      { person: "JASPER", entries: ["J244"], to: "" }));
  });

  it("with one other place left, Jasper keeps it; with none, there is no new person to make", async () => {
    togetherApi();
    const { unmount } = open(J244, 1);
    expect(await screen.findByText("This Jasper becomes part of Jasper Reed Hollis, and Jasper keeps the other "
      + "place. You can undo it.")).toBeInTheDocument();
    unmount();
    open(J244, 0);
    expect(await screen.findByText("This Jasper becomes part of Jasper Reed Hollis. You can undo it."))
      .toBeInTheDocument();
    expect(screen.queryByRole("button", { name: /A new person of their own/ })).not.toBeInTheDocument();
  });

  it("with no entry of its own on the page, the box holds the first name and nothing is picked", async () => {
    const { search } = togetherApi();
    open(place("J141", "141"));
    expect(screen.getByRole("searchbox")).toHaveValue("Jasper");
    await waitFor(() => expect(search).toHaveBeenCalledWith(UID, "Jasper", { offset: 0 }));
    expect(screen.getByRole("button", { name: "Move here" })).toBeDisabled();
    expect(screen.queryByText(/The book says/)).not.toBeInTheDocument();
  });

  it("a refusal is shown, and the panel stays; Cancel closes it", async () => {
    const { change } = togetherApi();
    change.mockRejectedValue(new ApiError(409, "That place is not part of this person any more."));
    const { onDone, onCancel } = open();
    await waitFor(() => expect(names()[0]).toBe("Jasper Reed Hollis"));
    fireEvent.click(screen.getByRole("button", { name: "Move here" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("That place is not part of this person any more.");
    expect(onDone).not.toHaveBeenCalled();
    fireEvent.click(within(screen.getByRole("group")).getByRole("button", { name: "Cancel" }));
    expect(onCancel).toHaveBeenCalled();
  });

  it("when the only match is the person, says no one else matches", async () => {
    const { search } = togetherApi();
    const self = { ...ROWS[0], id: ENTRIES.JASPER.person.id, name: "Jasper Reed Hollis" };
    search.mockResolvedValue({ total: 1, people: [self], build: BUILT });
    const { container } = open();
    expect(await screen.findByText("No one else in your book matches \u201cJasper Reed Hollis\u201d."))
      .toBeInTheDocument();
    expect(names()).toEqual([]);
    expectOwnerWords(container);
  });

  it("a failed search says so, never that no one matches", async () => {
    const { search } = togetherApi();
    search.mockRejectedValue(new Error("network"));
    open();
    expect(await screen.findByRole("alert")).toHaveTextContent("Something went wrong. Please try again.");
    expect(screen.queryByText(/No one in your book matches/)).not.toBeInTheDocument();
  });
});
