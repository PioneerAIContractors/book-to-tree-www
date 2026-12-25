import { fireEvent, screen, waitFor, within } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { BUILT, UID } from "../test/fixtures";
import { expectOwnerWords } from "../test/ownerWords";
import { renderApp, where } from "../test/render";
import { JASPER_LABELS, JASPER_PLACES, togetherApi } from "../test/together";

afterEach(() => vi.restoreAllMocks());

const JASPER_SAYS = "We put him together from seven places in the book. If a place is about someone else, move it "
  + "to the right person.";
const cardOf = (label: string) => [...document.querySelectorAll<HTMLElement>("article.cw-place")]
  .find((a) => a.querySelector(".cw-pg")?.textContent === `page ${label}`)!;

describe("Together", () => {
  it("opens the first person of the list when none is given", async () => {
    togetherApi();
    renderApp(`/books/${UID}/together`);
    await waitFor(() => expect(where()).toBe(`/books/${UID}/together/JASPER`));
    expect(await screen.findByText(JASPER_SAYS)).toBeInTheDocument();
  });

  it("Jasper's screen shows his seven places, the list shows '7 places', and there is no total anywhere", async () => {
    togetherApi();
    const { container } = renderApp(`/books/${UID}/together/JASPER`);
    expect(await screen.findByText(JASPER_SAYS)).toBeInTheDocument();
    expect(screen.getByRole("heading", { level: 1, name: "Jasper" })).toBeInTheDocument();
    expect(screen.getByText("People we put together from more than one place in the book")).toBeInTheDocument();
    for (const l of JASPER_LABELS) expect(screen.getByText(`page ${l}`)).toBeInTheDocument();
    expect(container.querySelectorAll("article.cw-place")).toHaveLength(7);
    expect(screen.getByText("Jasper Reed Hollis has an entry of his own on this page.")).toBeInTheDocument();
    expect(screen.getByText("a child of Jasper Otis Hollis and Nora Belle Quist")).toBeInTheDocument();
    expect(screen.getByText("7 places")).toBeInTheDocument();
    expect(screen.getByText("5 places")).toBeInTheDocument();
    expect(screen.getByText("7 places").closest("button")).toHaveAttribute("aria-current", "true");
    expect(container.textContent).not.toMatch(/\d+ people/);
    expect(screen.getByRole("button", { name: "+ Add a place from the book to Jasper" })).toBeInTheDocument();
    expectOwnerWords(container);
  });

  it("Next person opens Clara, and Previous takes you back", async () => {
    togetherApi();
    renderApp(`/books/${UID}/together/JASPER`);
    await screen.findByText(JASPER_SAYS);
    expect(screen.getByRole("button", { name: "\u2039 Previous" })).toBeDisabled();
    fireEvent.click(screen.getByRole("button", { name: "Next person \u203a" }));
    await waitFor(() => expect(where()).toBe(`/books/${UID}/together/CATH`));
    expect(await screen.findByText("We put her together from five places in the book. If a place is about someone "
      + "else, move it to the right person.")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "\u2039 Previous" }));
    await waitFor(() => expect(where()).toBe(`/books/${UID}/together/JASPER`));
  });

  it("Show more people fetches the next ones, and Next person past the last one fetches them too", async () => {
    const { together } = togetherApi();
    renderApp(`/books/${UID}/together/CATH`);
    await screen.findByText("5 places");
    fireEvent.click(screen.getByRole("button", { name: "Next person \u203a" }));
    await waitFor(() => expect(together).toHaveBeenCalledWith(UID, { after: "2" }));
    await waitFor(() => expect(where()).toBe(`/books/${UID}/together/MICHAEL`));
    expect(await screen.findByText("4 places")).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "Show more people" })).not.toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Next person \u203a" })).toBeDisabled();
  });

  it("the list scrolls in its own box and says when more people are further down", async () => {
    togetherApi();
    const { container } = renderApp(`/books/${UID}/together/JASPER`);
    await screen.findByText(JASPER_SAYS);
    const box = container.querySelector<HTMLElement>("ul.cw-together-people")!;
    const size = (scrollTop: number) => {
      for (const [k, v] of Object.entries({ scrollHeight: 600, clientHeight: 300, scrollTop })) {
        Object.defineProperty(box, k, { configurable: true, value: v });
      }
      fireEvent.scroll(box);
    };
    expect(screen.queryByText("More people further down \u2193")).toBeNull();
    size(0);
    expect(await screen.findByText("More people further down \u2193")).toBeInTheDocument();
    size(300);
    await waitFor(() => expect(screen.queryByText("More people further down \u2193")).toBeNull());
    expect(screen.getByRole("button", { name: "Next person \u203a" })).toBeInTheDocument();
  });

  it("Show more people adds the next people to the list", async () => {
    const { together } = togetherApi();
    renderApp(`/books/${UID}/together/JASPER`);
    await screen.findByText(JASPER_SAYS);
    fireEvent.click(screen.getByRole("button", { name: "Show more people" }));
    expect(await screen.findByText("4 places")).toBeInTheDocument();
    expect(together).toHaveBeenCalledWith(UID, { after: "2" });
    expect(where()).toBe(`/books/${UID}/together/JASPER`);
  });

  it("Look up anyone opens the person picked, and one from one place says so", async () => {
    const { search } = togetherApi();
    search.mockResolvedValue({ total: 1, build: BUILT,
      people: [{ id: "EMMA", name: "Emma Candler", line: "born 1880", page: "77", group: "emma candler" }] });
    const { container } = renderApp(`/books/${UID}/together/JASPER`);
    await screen.findByText(JASPER_SAYS);
    fireEvent.change(screen.getByRole("searchbox", { name: "Look up anyone in the book\u2026" }),
      { target: { value: "Emma" } });
    fireEvent.click(await screen.findByText("Emma Candler"));
    await waitFor(() => expect(where()).toBe(`/books/${UID}/together/EMMA`));
    expect(await screen.findByText("We found Emma in one place in the book. If another place is about her, add it."))
      .toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "These are all different people" })).not.toBeInTheDocument();
    expect(screen.getByRole("searchbox", { name: "Look up anyone in the book\u2026" })).toHaveValue("");
    expectOwnerWords(container);
  });

  it("These are all different people sends nothing until Yes, then pulls six places apart", async () => {
    const { change } = togetherApi();
    const { container } = renderApp(`/books/${UID}/together/JASPER`);
    await screen.findByText(JASPER_SAYS);
    fireEvent.click(screen.getByRole("button", { name: "These are all different people" }));
    expect(screen.getByText("Make each of these seven places a person of their own? You can undo it."))
      .toBeInTheDocument();
    expectOwnerWords(container);
    fireEvent.click(screen.getByRole("button", { name: "Cancel" }));
    expect(change).not.toHaveBeenCalled();
    fireEvent.click(screen.getByRole("button", { name: "These are all different people" }));
    fireEvent.click(screen.getByRole("button", { name: "Yes, all different people" }));
    await waitFor(() => expect(change).toHaveBeenCalledWith(UID, "split",
      { person: "JASPER", apart: JASPER_PLACES.slice(1).map((p) => p.entry) }));
    expect(change.mock.calls[0][2]).toMatchObject({ apart: expect.arrayContaining(["J244"]) });
    expect((change.mock.calls[0][2] as { apart: string[] }).apart).toHaveLength(6);
  });

  it("Move… opens under its card, and a move reads the places again", async () => {
    const { change, entries } = togetherApi();
    renderApp(`/books/${UID}/together/JASPER`);
    await screen.findByText(JASPER_SAYS);
    const before = entries.mock.calls.length;
    fireEvent.click(within(cardOf("244")).getByRole("button", { name: "Move\u2026" }));
    const panel = screen.getByRole("group", { name: "Move the Jasper on page 244 to\u2026" });
    expect(panel.previousElementSibling?.contains(cardOf("244"))).toBe(true);
    expect(await within(panel).findByText("This Jasper becomes part of Jasper Reed Hollis, and the other six "
      + "places stay together. You can undo it.")).toBeInTheDocument();
    fireEvent.click(within(panel).getByRole("button", { name: "Move here" }));
    await waitFor(() => expect(change).toHaveBeenCalledWith(UID, "move_entry",
      { person: "JASPER", entries: ["J244"], to: "HOLLIS" }));
    await waitFor(() => expect(entries.mock.calls.length).toBeGreaterThan(before));
    await waitFor(() => expect(screen.queryByRole("group", { name: "Move the Jasper on page 244 to\u2026" }))
      .not.toBeInTheDocument());
  });

  it("on a tablet or a phone the cards are one to a row, so Move… opens right under its own card", async () => {
    const narrow = (query: string) => ({ matches: query.includes("max-width"), media: query, onchange: null,
      addEventListener: () => {}, removeEventListener: () => {}, addListener: () => {}, removeListener: () => {},
      dispatchEvent: () => false });
    vi.stubGlobal("matchMedia", vi.fn(narrow));
    togetherApi();
    renderApp(`/books/${UID}/together/JASPER`);
    await screen.findByText(JASPER_SAYS);
    fireEvent.click(within(cardOf("141")).getByRole("button", { name: "Move\u2026" }));
    const panel = screen.getByRole("group", { name: "Move the Jasper on page 141 to\u2026" });
    expect(panel.previousElementSibling?.contains(cardOf("141"))).toBe(true);
    expect(panel.previousElementSibling?.contains(cardOf("244"))).toBe(false);
    vi.unstubAllGlobals();
  });

  it("+ Add a place opens the place search for Jasper", async () => {
    togetherApi();
    renderApp(`/books/${UID}/together/JASPER`);
    await screen.findByText(JASPER_SAYS);
    fireEvent.click(screen.getByRole("button", { name: "+ Add a place from the book to Jasper" }));
    expect(screen.getByRole("group", { name: "Add a place to Jasper" })).toBeInTheDocument();
    expect(await screen.findByText("page 820")).toBeInTheDocument();
  });

  it("a failed look-up says so, never that no one matches", async () => {
    const { search } = togetherApi();
    search.mockRejectedValue(new Error("network"));
    renderApp(`/books/${UID}/together/JASPER`);
    await screen.findByText(JASPER_SAYS);
    fireEvent.change(screen.getByRole("searchbox", { name: "Look up anyone in the book\u2026" }),
      { target: { value: "Emma" } });
    expect(await screen.findByRole("alert")).toHaveTextContent("Something went wrong. Please try again.");
    expect(screen.queryByText(/No one in your book matches/)).not.toBeInTheDocument();
  });
});
