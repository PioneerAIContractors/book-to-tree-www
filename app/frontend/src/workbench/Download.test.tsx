import { fireEvent, screen } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { api } from "../api";
import { BUILT, UID, WORKBENCH } from "../test/fixtures";
import { expectOwnerWords } from "../test/ownerWords";
import { renderApp } from "../test/render";

beforeEach(() => {
  vi.spyOn(api, "workbench").mockResolvedValue(WORKBENCH);
  vi.spyOn(api, "search").mockResolvedValue({ total: 0, people: [], build: BUILT });
});
afterEach(() => vi.restoreAllMocks());

describe("Download", () => {
  it("one big button downloads the file", async () => {
    const { container } = renderApp(`/books/${UID}/download`);
    expect(await screen.findByRole("heading", { name: "Download your family tree" })).toBeInTheDocument();
    expect(screen.getByText("One file with everyone in your book. It opens in Ancestry, MyHeritage, RootsMagic and "
      + "most family tree programs.")).toBeInTheDocument();
    const link = screen.getByRole("link", { name: "Download my family tree" });
    expect(link).toHaveAttribute("href", `/api/books/${UID}/files/gedcom`);
    expect(link).toHaveAttribute("download");
    expect(screen.getByText("A .ged file. Your changes are in it, and you can download again any time."))
      .toBeInTheDocument();
    expect(screen.getByText("Download").closest("a")).toHaveAttribute("aria-current", "page");
    expectOwnerWords(container);
  });

  it("gives the tip and the three points, verbatim", async () => {
    const { container } = renderApp(`/books/${UID}/download`);
    await screen.findByRole("heading", { name: "Download your family tree" });
    const main = container.querySelector("main")!.textContent!;
    expect(main).toContain("Tip: open it in a new, empty tree first. Look it over before you add it to a tree you "
      + "already keep.");
    expect(screen.getByText("Tip:").tagName).toBe("STRONG");
    expect(main).toContain("Our team checked your tree, but a few mistakes may still be there:");
    for (const point of ["Someone may show up twice.", "A child may be missing their parents where a page turned.",
      "Someone the book only mentions may be in the tree."]) {
      expect(screen.getByText(point)).toBeInTheDocument();
    }
    expect(main).toContain("Found one? Open the person and fix it, or tell us.");
  });

  it("'tell us' opens the message box with no person", async () => {
    renderApp(`/books/${UID}/download`);
    fireEvent.click(await screen.findByRole("button", { name: "tell us" }));
    expect(screen.getByRole("dialog", { name: "Tell us what's wrong" })).toBeInTheDocument();
    expect(screen.getByText("We'll send your message to our team. Our team fixes it and emails you, and the fix "
      + "shows in your changes.")).toBeInTheDocument();
  });
});
