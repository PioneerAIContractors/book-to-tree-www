import { fireEvent, screen, waitFor, within } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { api } from "../api";
import { BUILT, ROWS, UID } from "../test/fixtures";
import { expectOwnerWords } from "../test/ownerWords";
import { personApi } from "../test/personApi";
import { renderApp } from "../test/render";

afterEach(() => vi.restoreAllMocks());

describe("Relatives", () => {
  it("Remove the father sends set_parents with father empty and the mother kept", async () => {
    const { change } = personApi();
    const { container } = renderApp(`/books/${UID}/people/EK`, { team: true });
    fireEvent.click(await screen.findByRole("button", { name: "Change a relative" }));
    const dialog = screen.getByRole("dialog", { name: "Change a relative" });
    const father = within(dialog).getByText("Father").closest("li")!;
    expect(father.textContent).toContain("John Kemp");
    expectOwnerWords(container);
    fireEvent.click(within(father).getByRole("button", { name: "Remove" }));
    await waitFor(() => expect(change).toHaveBeenCalledWith(UID, "set_parents",
      { children: ["EK"], father: "", mother: "HO" }));
  });

  it("Remove a husband or wife sends remove_marriage", async () => {
    const { change } = personApi();
    renderApp(`/books/${UID}/people/G1`, { team: true });
    fireEvent.click(await screen.findByRole("button", { name: "Change a relative" }));
    const wife = within(screen.getByRole("dialog")).getByText("Wife").closest("li")!;
    fireEvent.click(within(wife).getByRole("button", { name: "Remove" }));
    await waitFor(() => expect(change).toHaveBeenCalledWith(UID, "remove_marriage", { a: "G1", b: "EK" }));
  });

  it("Change… the father picks someone from the tree", async () => {
    const { change } = personApi();
    vi.spyOn(api, "search").mockResolvedValue({ total: 3, people: ROWS, build: BUILT });
    renderApp(`/books/${UID}/people/EK`, { team: true });
    fireEvent.click(await screen.findByRole("button", { name: "Change a relative" }));
    const father = within(screen.getByRole("dialog")).getByText("Father").closest("li")!;
    fireEvent.click(within(father).getByRole("button", { name: "Change\u2026" }));
    fireEvent.change(screen.getByRole("searchbox", { name: "Who is Eliza's father?" }), { target: { value: "Oscar" } });
    fireEvent.click(await screen.findByText("born 1850 \u00b7 married to Eliza Kemp"));
    await waitFor(() => expect(change).toHaveBeenCalledWith(UID, "set_parents",
      { children: ["EK"], father: "GL", mother: "HO" }));
  });

  it("Add a relative, Child, someone new: add_person with father set to the person (a man)", async () => {
    const { change } = personApi();
    const { container } = renderApp(`/books/${UID}/people/G1`, { team: true });
    fireEvent.click(await screen.findByRole("button", { name: "Add a relative" }));
    const dialog = screen.getByRole("dialog", { name: "Add a relative" });
    fireEvent.click(within(dialog).getByRole("radio", { name: "Child" }));
    fireEvent.click(within(dialog).getByRole("button", { name: "Someone new" }));
    expectOwnerWords(container);
    fireEvent.change(within(dialog).getByRole("textbox", { name: "Name" }), { target: { value: "Mary Ann Fenwick" } });
    fireEvent.click(within(dialog).getByRole("button", { name: "Save" }));
    await waitFor(() => expect(change).toHaveBeenCalledWith(UID, "add_person",
      { page: "050", fields: { name: "Mary Ann Fenwick" }, father: "G1" }));
  });

  it("Add a relative, Father, someone new: a man, linked as the parent", async () => {
    const { change } = personApi();
    renderApp(`/books/${UID}/people/G1`, { team: true });
    fireEvent.click(await screen.findByRole("button", { name: "Add a relative" }));
    const dialog = screen.getByRole("dialog");
    fireEvent.click(within(dialog).getByRole("radio", { name: "Father" }));
    fireEvent.click(within(dialog).getByRole("button", { name: "Someone new" }));
    expect(within(dialog).getByRole("radio", { name: "Man" })).toBeChecked();
    fireEvent.change(within(dialog).getByRole("textbox", { name: "Name" }), { target: { value: "Abraham Fenwick" } });
    fireEvent.click(within(dialog).getByRole("button", { name: "Save" }));
    await waitFor(() => expect(change).toHaveBeenCalledWith(UID, "add_person",
      { page: "050", fields: { name: "Abraham Fenwick", sex: "M" }, child: "G1" }));
  });
});
