import { fireEvent, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { UID } from "../test/fixtures";
import { expectOwnerWords } from "../test/ownerWords";
import { OSCAR } from "../test/people";
import { personApi } from "../test/personApi";
import { renderApp } from "../test/render";

afterEach(() => vi.restoreAllMocks());

describe("FixDialog", () => {
  it("Fix sends only the changed fields", async () => {
    const { change } = personApi();
    const { container } = renderApp(`/books/${UID}/people/G1`);
    fireEvent.click(await screen.findByRole("button", { name: "Fix a spelling or date" }));
    expect(screen.getByRole("dialog", { name: "Fix Oscar's details" })).toBeInTheDocument();
    expect(screen.getByText("The book says:")).toBeInTheDocument();
    expect(screen.getByRole("textbox", { name: "Name" })).toHaveValue("Oscar Fenwick");
    expect(screen.getByRole("textbox", { name: "Born" })).toHaveValue("4 July 1801");
    expect(screen.getByRole("textbox", { name: "Born, where" })).toHaveValue("Dayton, Ohio");
    expect(screen.queryByRole("textbox", { name: "Christened" })).not.toBeInTheDocument();
    expectOwnerWords(container);
    fireEvent.change(screen.getByRole("textbox", { name: "Died" }), { target: { value: "1871" } });
    fireEvent.change(screen.getByRole("textbox", { name: "Died, where" }), { target: { value: "Ohio" } });
    fireEvent.click(screen.getByRole("button", { name: "Save" }));
    await waitFor(() => expect(change).toHaveBeenCalledWith(UID, "edit_person",
      { person: "G1", fields: { death_date: "1871" } }));
    await waitFor(() => expect(screen.queryByRole("dialog")).not.toBeInTheDocument());
  });

  it("while Save is on its way its row is busy and a second tap sends nothing, until it fails", async () => {
    const { change } = personApi();
    let fail: (e: Error) => void = () => {};
    change.mockImplementation(() => new Promise((_, reject) => { fail = reject; }));
    renderApp(`/books/${UID}/people/G1`);
    fireEvent.click(await screen.findByRole("button", { name: "Fix a spelling or date" }));
    fireEvent.change(screen.getByRole("textbox", { name: "Died" }), { target: { value: "1871" } });
    const save = screen.getByRole("button", { name: "Save" });
    const row = save.parentElement!;
    expect(row).toHaveAttribute("aria-busy", "false");
    fireEvent.click(save);
    fireEvent.click(save);
    expect(change).toHaveBeenCalledTimes(1);
    expect(row).toHaveAttribute("aria-busy", "true");
    fail(new Error("offline"));
    expect(await screen.findByText("Something went wrong. Please try again.")).toBeInTheDocument();
    expect(row).toHaveAttribute("aria-busy", "false");
  });

  it("the book's line follows the box being fixed", async () => {
    const died = { kind: "died", date: "1870", place: "Ohio", spouse: "", page: { scan: "050", label: "50" },
      quote: { scan: "050", label: "50", text: "He died in 1870 at his home in Ohio.", marks: ["1870", "Ohio"],
        focus: null, caption: null } };
    personApi({ G1: { ...OSCAR, facts: [OSCAR.facts[0], OSCAR.facts[1], died] } });
    const { container } = renderApp(`/books/${UID}/people/G1`);
    fireEvent.click(await screen.findByRole("button", { name: "Fix a spelling or date" }));
    const said = () => container.querySelector(".cw-fix-book blockquote")!.textContent;
    const marked = () => [...container.querySelectorAll(".cw-fix-book mark")].map((m) => m.textContent);
    expect(said()).toBe("OSCAR FENWICK was born 4 July 1801 in Lancaster.");
    fireEvent.focus(screen.getByRole("textbox", { name: "Died, where" }));
    expect(said()).toBe("He died in 1870 at his home in Ohio.");
    expect(marked()).toEqual(["1870", "Ohio"]);
    fireEvent.focus(screen.getByRole("textbox", { name: "Born" }));  // no line of its own: the person's
    expect(said()).toBe("OSCAR FENWICK was born 4 July 1801 in Lancaster.");
    fireEvent.focus(screen.getByRole("textbox", { name: "Died" }));
    fireEvent.focus(screen.getByRole("textbox", { name: "Name" }));
    expect(said()).toBe("OSCAR FENWICK was born 4 July 1801 in Lancaster.");
  });

  it("offers Christened and Buried when the person has them, and Cancel changes nothing", async () => {
    const { change } = personApi({ G1: { ...OSCAR, facts: [...OSCAR.facts,
      { kind: "christened", date: "1801", place: "", spouse: "", page: null },
      { kind: "buried", date: "1870", place: "Dayton", spouse: "", page: null }] } });
    renderApp(`/books/${UID}/people/G1`);
    fireEvent.click(await screen.findByRole("button", { name: "Fix a spelling or date" }));
    expect(screen.getByRole("textbox", { name: "Christened" })).toHaveValue("1801");
    expect(screen.getByRole("textbox", { name: "Buried, where" })).toHaveValue("Dayton");
    fireEvent.click(screen.getByRole("button", { name: "Cancel" }));
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
    expect(change).not.toHaveBeenCalled();
  });
});
