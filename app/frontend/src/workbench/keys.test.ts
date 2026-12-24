import { fireEvent, render } from "@testing-library/react";
import { createElement } from "react";
import { describe, expect, it, vi } from "vitest";
import { useKeys } from "./keys";

function Keys({ onZ }: { onZ: () => void }) {
  useKeys({ z: onZ });
  return createElement("div", null,
    createElement("input", { "aria-label": "box" }),
    createElement("textarea", { "aria-label": "note" }),
    createElement("div", { contentEditable: true, "aria-label": "free", suppressContentEditableWarning: true }));
}

describe("useKeys", () => {
  it("keys never fire inside an input", () => {
    const onZ = vi.fn();
    const { getByLabelText } = render(createElement(Keys, { onZ }));
    fireEvent.keyDown(getByLabelText("box"), { key: "z" });
    fireEvent.keyDown(getByLabelText("note"), { key: "z" });
    fireEvent.keyDown(getByLabelText("free"), { key: "z" });
    expect(onZ).not.toHaveBeenCalled();
    fireEvent.keyDown(document.body, { key: "z" });
    expect(onZ).toHaveBeenCalledTimes(1);
  });

  it("no key acts on the screen behind an open dialog", () => {
    const onZ = vi.fn();
    render(createElement(Keys, { onZ }));
    const dialog = document.createElement("div");
    dialog.setAttribute("role", "dialog");
    dialog.setAttribute("aria-modal", "true");
    document.body.appendChild(dialog);
    fireEvent.keyDown(document.body, { key: "z" });
    expect(onZ).not.toHaveBeenCalled();
    dialog.remove();
    fireEvent.keyDown(document.body, { key: "z" });
    expect(onZ).toHaveBeenCalledTimes(1);
  });

  it("leaves the browser's own shortcuts alone", () => {
    const onZ = vi.fn();
    render(createElement(Keys, { onZ }));
    fireEvent.keyDown(document.body, { key: "z", ctrlKey: true });
    fireEvent.keyDown(document.body, { key: "z", metaKey: true });
    expect(onZ).not.toHaveBeenCalled();
  });
});
