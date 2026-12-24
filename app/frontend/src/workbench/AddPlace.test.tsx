import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { BUILT, UID } from "../test/fixtures";
import { expectOwnerWords } from "../test/ownerWords";
import { place } from "../test/people";
import { ENTRIES, X820, quoteText, togetherApi } from "../test/together";
import AddPlace from "./AddPlace";

afterEach(() => vi.restoreAllMocks());

function open() {
  const onDone = vi.fn();
  const onCancel = vi.fn();
  const view = render(<AddPlace uid={UID} person={ENTRIES.JASPER.person} onDone={onDone} onCancel={onCancel} />);
  return { ...view, onDone, onCancel };
}

describe("AddPlace", () => {
  it("lists places from anywhere in the book, and none of Jasper's own", async () => {
    const { places } = togetherApi();
    const { container } = open();
    expect(screen.getByRole("group", { name: "Add a place to Jasper" })).toBeInTheDocument();
    expect(screen.getByRole("searchbox")).toHaveValue("Jasper");
    await waitFor(() => expect(places).toHaveBeenCalledWith(UID, "Jasper", { offset: 0 }));
    expect(await screen.findByText("page 820")).toBeInTheDocument();
    expect(screen.getByText(quoteText(X820.quote.text))).toBeInTheDocument();
    expect(screen.getByText("now part of Jasper Thornbury")).toBeInTheDocument();
    expect(screen.queryByText("page 141")).not.toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Move into Jasper" })).toBeDisabled();
    expectOwnerWords(container);
  });

  it("Move into Jasper sends the place from its person to Jasper", async () => {
    const { change } = togetherApi();
    const { onDone } = open();
    fireEvent.click(await screen.findByText("page 820"));
    fireEvent.click(screen.getByRole("button", { name: "Move into Jasper" }));
    await waitFor(() => expect(change).toHaveBeenCalledWith(UID, "move_entry",
      { person: "WL", entries: ["X820"], to: "JASPER" }));
    expect(onDone).toHaveBeenCalled();
  });

  it("a place that is its person's only one says nothing about who it is part of", async () => {
    const { places } = togetherApi();
    places.mockResolvedValue({ total: 1, build: BUILT,
      places: [place("Y9", "9", { person: "WX", personName: "Jasper X", personPlaces: 1 })] });
    open();
    expect(await screen.findByText("page 9")).toBeInTheDocument();
    expect(screen.queryByText(/now part of/)).not.toBeInTheDocument();
  });

  it("Cancel closes it", async () => {
    togetherApi();
    const { onCancel } = open();
    fireEvent.click(screen.getByRole("button", { name: "Cancel" }));
    expect(onCancel).toHaveBeenCalled();
  });

  it("a failed search says so, never that no place matches", async () => {
    const { places } = togetherApi();
    places.mockRejectedValue(new Error("network"));
    open();
    expect(await screen.findByRole("alert")).toHaveTextContent("Something went wrong. Please try again.");
    expect(screen.queryByText("No place in your book matches that.")).not.toBeInTheDocument();
  });
});
