import { fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { api } from "../api";
import { BUILT, ROWS, UID } from "../test/fixtures";
import { expectOwnerWords } from "../test/ownerWords";
import PersonPicker from "./PersonPicker";

afterEach(() => vi.restoreAllMocks());

describe("PersonPicker", () => {
  it("searches the tree and picks one, leaving one person out", async () => {
    const search = vi.spyOn(api, "search").mockResolvedValue({ total: 3, people: ROWS, build: BUILT });
    const onPick = vi.fn();
    const { container } = render(<PersonPicker uid={UID} title="Who is Eliza's father?" onPick={onPick} exclude="G1" />);
    fireEvent.change(screen.getByRole("searchbox", { name: "Who is Eliza's father?" }), { target: { value: "Oscar" } });
    expect(await screen.findByText("born 1840 \u00b7 child of Oscar Fenwick")).toBeInTheDocument();
    expect(search).toHaveBeenLastCalledWith(UID, "Oscar", { offset: 0 });
    expect(container.textContent).not.toContain("child of Abraham Fenwick");
    expectOwnerWords(container);
    fireEvent.click(screen.getByText("born 1840 \u00b7 child of Oscar Fenwick"));
    expect(onPick).toHaveBeenCalledWith("G2");
  });

  it("says no one else matches when the one left out was the only match", async () => {
    vi.spyOn(api, "search").mockResolvedValue({ total: 1, people: ROWS.slice(0, 1), build: BUILT });
    render(<PersonPicker uid={UID} title="Who is Eliza's father?" onPick={vi.fn()} exclude="G1" />);
    fireEvent.change(screen.getByRole("searchbox", { name: "Who is Eliza's father?" }), { target: { value: "Oscar" } });
    expect(await screen.findByText("No one else in your book matches \u201cOscar\u201d.")).toBeInTheDocument();
  });
});
