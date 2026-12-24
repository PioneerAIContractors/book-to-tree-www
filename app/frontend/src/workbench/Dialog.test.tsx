import { fireEvent, render, screen } from "@testing-library/react";
import { useState } from "react";
import { describe, expect, it, vi } from "vitest";
import Dialog from "./Dialog";

function Opener({ onClose = () => {} }: { onClose?: () => void }) {
  const [open, setOpen] = useState(false);
  return (
    <>
      <button type="button" onClick={() => setOpen(true)}>Fix</button>
      {open && (
        <Dialog title="Fix Oscar's details" onClose={() => { onClose(); setOpen(false); }}>
          <input aria-label="Name" />
          <button type="button">Save</button>
        </Dialog>
      )}
    </>
  );
}

describe("Dialog", () => {
  it("takes the focus when it opens, without opening a phone's keyboard, and gives it back when it closes", () => {
    render(<Opener />);
    const fix = screen.getByRole("button", { name: "Fix" });
    fix.focus();
    fireEvent.click(fix);
    const dialog = screen.getByRole("dialog", { name: "Fix Oscar's details" });
    expect(document.activeElement).toBe(dialog);  // the box itself, not a text box
    fireEvent.keyDown(dialog, { key: "Escape" });
    expect(screen.queryByRole("dialog")).toBeNull();
    expect(document.activeElement).toBe(fix);
  });

  it("closes on Escape wherever the focus is", () => {
    const onClose = vi.fn();
    render(<Opener onClose={onClose} />);
    fireEvent.click(screen.getByRole("button", { name: "Fix" }));
    (document.activeElement as HTMLElement).blur();
    fireEvent.keyDown(document.body, { key: "Escape" });
    expect(onClose).toHaveBeenCalledTimes(1);
  });

  it("keeps Tab inside the dialog", () => {
    render(<Opener />);
    fireEvent.click(screen.getByRole("button", { name: "Fix" }));
    const name = screen.getByRole("textbox", { name: "Name" });
    const save = screen.getByRole("button", { name: "Save" });
    save.focus();
    fireEvent.keyDown(save, { key: "Tab" });
    expect(document.activeElement).toBe(name);
    fireEvent.keyDown(name, { key: "Tab", shiftKey: true });
    expect(document.activeElement).toBe(save);
  });

  it("holds the page behind still while it is open", () => {
    render(<Opener />);
    expect(document.body.style.overflow).toBe("");
    fireEvent.click(screen.getByRole("button", { name: "Fix" }));
    expect(document.body.style.overflow).toBe("hidden");
    fireEvent.keyDown(screen.getByRole("dialog"), { key: "Escape" });
    expect(document.body.style.overflow).toBe("");
  });
});
