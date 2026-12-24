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
