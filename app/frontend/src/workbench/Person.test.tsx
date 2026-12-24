import { fireEvent, screen, waitFor, within } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { api } from "../api";
import { BUILT, UID } from "../test/fixtures";
import { expectOwnerWords } from "../test/ownerWords";
import { OSCAR } from "../test/people";
import { personApi } from "../test/personApi";
import { renderApp, where } from "../test/render";

afterEach(() => vi.restoreAllMocks());

describe("Person", () => {
  it("names the person and the book in the browser's tab, and only the book once it is closed", async () => {
    personApi();
    renderApp(`/books/${UID}/people/G1`);
    await screen.findByRole("heading", { name: "Oscar Fenwick" });
    await waitFor(() => expect(document.title).toBe("Oscar Fenwick \u00b7 The Fenwick Family History \u00b7 book2tree"));
    fireEvent.click(screen.getByRole("link", { name: "My tree" }));
    await waitFor(() => expect(document.title).toBe("The Fenwick Family History \u00b7 book2tree"));
  });

  it("shows the questions about this family as a banner the owner can ignore", async () => {
    personApi();
    const { container } = renderApp(`/books/${UID}/people/G1`);
    const count = await screen.findByText("2 quick questions about this family");
    expect(count.closest("p")!.textContent).toBe(
      "2 quick questions about this family \u00b7 Oscar may be listed twice in the book.");
    expectOwnerWords(container);
    fireEvent.click(screen.getByRole("button", { name: "Answer them" }));
    await waitFor(() => expect(where()).toBe(`/books/${UID}/people/G1/questions/1`));
  });

  it("reads one question in the singular, and shows no banner with none", async () => {
    personApi({ G1: { ...OSCAR, questions: { about: "Oscar Fenwick", items: [OSCAR.questions.items[0]] } } });
    const view = renderApp(`/books/${UID}/people/G1`);
    expect(await screen.findByText("1 quick question about this family")).toBeInTheDocument();
    view.unmount();
    renderApp(`/books/${UID}/people/EK`);
    await screen.findByRole("heading", { name: "Eliza Kemp" });
    expect(screen.queryByText(/quick question/)).not.toBeInTheDocument();
  });

  it("shows the name, the life, and each fact with its page", async () => {
    personApi();
    const { container } = renderApp(`/books/${UID}/people/G1`);
    expect(await screen.findByRole("heading", { name: "Oscar Fenwick" })).toBeInTheDocument();
    expect(screen.getByText("1801 \u2013 1870")).toBeInTheDocument();
    const born = screen.getByText("Born").closest("tr")!;
    expect(born.textContent).toContain("4 July 1801 \u00b7 Dayton, Ohio");
    expect(within(born).getByText("page 47")).toBeInTheDocument();
    expect(screen.getByText("Married").closest("tr")!.textContent).toContain("Eliza Kemp");
    expect(screen.getByText("Died").closest("tr")!.textContent).toContain("1870 \u00b7 Ohio");
    expectOwnerWords(container);
  });

  it("'Born' with no date reads 'not given in the book'", async () => {
    personApi();
    renderApp(`/books/${UID}/people/EK`);
    const born = (await screen.findByText("Born")).closest("tr")!;
    expect(born.textContent).toContain("not given in the book");
  });

  it("names the family: parents not known, a wife, one daughter", async () => {
    personApi();
    renderApp(`/books/${UID}/people/G1`);
    expect(await screen.findByText("Not known yet")).toBeInTheDocument();
    expect(screen.getByText("Wife")).toBeInTheDocument();
    expect(screen.getByText("Daughter")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Mary Fenwick" })).toHaveAttribute("href", `/books/${UID}/people/C1`);
  });

  it("an unnamed child is not a link, and a worked-out parent says so", async () => {
    personApi();
    const { container } = renderApp(`/books/${UID}/people/EK`);
    expect(await screen.findByText("a son, no name printed")).toBeInTheDocument();
    expect(screen.queryByRole("link", { name: /no name printed/ })).not.toBeInTheDocument();
    expect(screen.getByText("Children")).toBeInTheDocument();
    expect(screen.getByText("Husband")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "John Kemp" })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Ann Kemp" }).parentElement!.textContent)
      .toContain("Ann Kemp worked out, not printed");
    expectOwnerWords(container);
  });

  it("shows where the book says it, with the name marked, and the way to the whole page", async () => {
    personApi();
    renderApp(`/books/${UID}/people/G1`);
    expect(await screen.findByText("From page 50 of the book")).toBeInTheDocument();
    expect(screen.getByText("OSCAR", { selector: "mark" })).toBeInTheDocument();
    fireEvent.click(screen.getByRole("link", { name: "See the whole page \u203a" }));
    await waitFor(() => expect(where()).toBe(`/books/${UID}/book/050`));
  });

  it("a left-out person shows Put him back, which undoes the line", async () => {
    personApi({ G1: { ...OSCAR, leftOut: 7 } });
    const undo = vi.spyOn(api, "undo").mockResolvedValue({ undone: [7], build: BUILT });
    const { container } = renderApp(`/books/${UID}/people/G1`);
    expect(await screen.findByText("Oscar is left out of your tree.")).toBeInTheDocument();
    expectOwnerWords(container);
    fireEvent.click(screen.getByRole("button", { name: "Put him back" }));
    await waitFor(() => expect(undo).toHaveBeenCalledWith(UID, 7, false));
  });

  it("a person made from seven places links to them; one made from one place does not", async () => {
    personApi();
    const view = renderApp(`/books/${UID}/people/JASPER`);
    const link = await screen.findByRole("link", { name: "See the seven places we put Jasper together from \u203a" });
    expect(link).toHaveAttribute("href", `/books/${UID}/together/JASPER`);
    expectOwnerWords(view.container);
    view.unmount();
    renderApp(`/books/${UID}/people/G1`);
    await screen.findByRole("heading", { name: "Oscar Fenwick" });
    expect(screen.queryByText(/places we put/)).not.toBeInTheDocument();
  });

  it("shows the three buttons and Tell us; our team's tools are not for the owner", async () => {
    personApi();
    renderApp(`/books/${UID}/people/G1`);
    expect(await screen.findByRole("button", { name: "Fix a spelling or date" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Same person as\u2026" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Not part of the family" })).toBeInTheDocument();
    const tell = screen.getByRole("button", { name: "Tell us" });
    expect(tell.closest("p")!.textContent).toBe("Something else wrong? Tell us");
  });
});
