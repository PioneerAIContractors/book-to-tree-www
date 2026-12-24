import { fireEvent, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { UID } from "../test/fixtures";
import { expectOwnerWords } from "../test/ownerWords";
import { personApi } from "../test/personApi";
import { renderApp } from "../test/render";

afterEach(() => vi.restoreAllMocks());

describe("TeamTools", () => {
  it("shows only for a team session", async () => {
    personApi();
    const owner = renderApp(`/books/${UID}/people/G1`);
    await screen.findByRole("heading", { name: "Oscar Fenwick" });
    expect(screen.queryByText("Team tools")).not.toBeInTheDocument();
    owner.unmount();
    const { container } = renderApp(`/books/${UID}/people/G1`, { team: true });
    expect(await screen.findByText("Team tools")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Change a relative" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Add a relative" })).toBeInTheDocument();
    expectOwnerWords(container);
  });

  it("each tool has a Close, since a phone has no Escape and no space around the tool", async () => {
    personApi();
    renderApp(`/books/${UID}/people/G1`, { team: true });
    for (const name of ["Change a relative", "Add a relative"]) {
      fireEvent.click(await screen.findByRole("button", { name }));
      expect(screen.getByRole("dialog", { name })).toBeInTheDocument();
      fireEvent.click(screen.getByRole("button", { name: "Close" }));
      expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
    }
  });
});
