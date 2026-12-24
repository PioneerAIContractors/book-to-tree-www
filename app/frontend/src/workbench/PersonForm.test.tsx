import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { UID } from "../test/fixtures";
import { expectOwnerWords } from "../test/ownerWords";
import PersonForm from "./PersonForm";

describe("PersonForm", () => {
  it("sends the fields filled in, with the sex picked", () => {
    const onSave = vi.fn();
    const { container } = render(<PersonForm uid={UID} page="050" onSave={onSave} />);
    expect(screen.getByRole("radio", { name: "Not known" })).toBeChecked();
    expectOwnerWords(container);
    fireEvent.change(screen.getByRole("textbox", { name: "Name" }), { target: { value: "Ann Kemp" } });
    fireEvent.click(screen.getByRole("radio", { name: "Woman" }));
    fireEvent.change(screen.getByRole("textbox", { name: "Born" }), { target: { value: "1808" } });
    fireEvent.change(screen.getByRole("textbox", { name: "Died, where" }), { target: { value: "Ohio" } });
    fireEvent.click(screen.getByRole("button", { name: "Save" }));
    expect(onSave).toHaveBeenCalledWith({ name: "Ann Kemp", sex: "F", birth_date: "1808", death_place: "Ohio" });
  });

  it("will not save without a name", () => {
    const onSave = vi.fn();
    render(<PersonForm uid={UID} page="050" onSave={onSave} />);
    expect(screen.getByRole("button", { name: "Save" })).toBeDisabled();
  });
});
