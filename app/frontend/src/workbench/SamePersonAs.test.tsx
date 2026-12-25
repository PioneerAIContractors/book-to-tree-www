import { fireEvent, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { api } from "../api";
import { BUILT, ROWS, UID } from "../test/fixtures";
import { expectOwnerWords } from "../test/ownerWords";
import { personApi } from "../test/personApi";
import { renderApp, where } from "../test/render";

afterEach(() => vi.restoreAllMocks());

describe("SamePersonAs", () => {
  it("lists the others and never the person, and Show me both opens the pair", async () => {
    const { change } = personApi();
    const search = vi.spyOn(api, "search").mockResolvedValue({ total: 3, people: ROWS, build: BUILT });
    const { container } = renderApp(`/books/${UID}/people/G1`);
    fireEvent.click(await screen.findByRole("button", { name: "Same person as\u2026" }));
    const dialog = screen.getByRole("dialog", { name: "Who else is Oscar?" });
    expect(screen.getByRole("searchbox", { name: "Who else is Oscar?" })).toHaveValue("Oscar");
    await waitFor(() => expect(search).toHaveBeenCalledWith(UID, "Oscar", { offset: 0 }));
    expect(await screen.findByText("born 1840 \u00b7 child of Oscar Fenwick")).toBeInTheDocument();
    expect(dialog.textContent).not.toContain("child of Abraham Fenwick");   // G1, the person, is left out
    expect(screen.getByText("Pick one and we show you both pages side by side, so you can be sure."))
      .toBeInTheDocument();
    const both = screen.getByRole("button", { name: "Show me both" });
    expect(both).toBeDisabled();
    expectOwnerWords(container);
    fireEvent.click(screen.getByText("born 1840 \u00b7 child of Oscar Fenwick"));
    expect(both).toBeEnabled();
    fireEvent.click(both);
    await waitFor(() => expect(where()).toBe(`/books/${UID}/people/G1/same-as/G2`));
    expect(change).not.toHaveBeenCalled();
  });

  it("when the only match is the person, says no one else matches", async () => {
    personApi();
    vi.spyOn(api, "search").mockResolvedValue({ total: 1, people: ROWS.filter((r) => r.id === "G1"), build: BUILT });
    renderApp(`/books/${UID}/people/G1`);
    fireEvent.click(await screen.findByRole("button", { name: "Same person as\u2026" }));
    expect(await screen.findByText("No one else in your book matches \u201cOscar\u201d.")).toBeInTheDocument();
  });

  it("a failed search says so, never that no one matches", async () => {
    personApi();
    vi.spyOn(api, "search").mockRejectedValue(new Error("network"));
    renderApp(`/books/${UID}/people/G1`);
    fireEvent.click(await screen.findByRole("button", { name: "Same person as\u2026" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("Something went wrong. Please try again.");
    expect(screen.queryByText(/No one in your book matches/)).not.toBeInTheDocument();
  });
});
