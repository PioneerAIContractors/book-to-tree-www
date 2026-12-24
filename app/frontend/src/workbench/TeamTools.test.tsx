import { screen } from "@testing-library/react";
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
});
