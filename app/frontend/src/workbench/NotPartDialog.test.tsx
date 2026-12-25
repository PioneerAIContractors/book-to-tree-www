import { fireEvent, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { UID } from "../test/fixtures";
import { expectOwnerWords } from "../test/ownerWords";
import { personApi } from "../test/personApi";
import { renderApp } from "../test/render";

afterEach(() => vi.restoreAllMocks());

describe("NotPartDialog", () => {
  it("sends leave_out only after Leave him out", async () => {
    const { change } = personApi();
    const { container } = renderApp(`/books/${UID}/people/G1`);
    fireEvent.click(await screen.findByRole("button", { name: "Not part of the family" }));
    expect(screen.getByRole("dialog", { name: "Leave Oscar Fenwick out of your tree?" })).toBeInTheDocument();
    expect(screen.getByText("Page 50 only mentions him. He stays in the book, but not in your tree or your download. "
      + "You can undo it.")).toBeInTheDocument();
    expectOwnerWords(container);
    expect(change).not.toHaveBeenCalled();
    fireEvent.click(screen.getByRole("button", { name: "Leave him out" }));
    await waitFor(() => expect(change).toHaveBeenCalledWith(UID, "leave_out", { people: ["G1"] }));
  });

  it("a woman's reads Leave her out, and Keep her closes", async () => {
    const { change } = personApi();
    renderApp(`/books/${UID}/people/EK`);
    fireEvent.click(await screen.findByRole("button", { name: "Not part of the family" }));
    expect(screen.getByText(/only mentions her\. She stays in the book/)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Leave her out" })).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Keep her" }));
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
    expect(change).not.toHaveBeenCalled();
  });
});
