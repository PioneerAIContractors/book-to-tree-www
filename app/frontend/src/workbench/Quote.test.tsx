import { render } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import Quote, { markRanges } from "./Quote";

describe("Quote", () => {
  it("marks a name folded, as whole words, every time it is there", () => {
    const text = "Jos\u00e9 Fenwick, son of JOSE, not Josef.";
    expect(markRanges(text, ["Jose"]).map(([s, e]) => text.slice(s, e))).toEqual(["Jos\u00e9", "JOSE"]);
  });

  it("merges marks that touch, and shows the caption", () => {
    const { container } = render(<Quote quote={{ scan: "047", label: "47", text: "Oscar Fenwick was born.",
      marks: ["Oscar", "Oscar Fenwick"], caption: { name: "Oscar Fenwick", line: "child of Abraham Fenwick" } }} />);
    expect([...container.querySelectorAll("mark")].map((m) => m.textContent)).toEqual(["Oscar Fenwick"]);
    expect(container.querySelector("figcaption")!.textContent).toBe("Oscar Fenwick child of Abraham Fenwick");
  });

  it("marks only the entry's own place when the quote says where it is", () => {
    const text = "Amos Reed, b. 1800. Ida Reed. Amos Reed, b. 1845.";
    const { container } = render(<Quote quote={{ scan: "068", label: "68", text, marks: ["Amos Reed"],
      focus: [30, 39], caption: null }} />);
    const marks = [...container.querySelectorAll("mark")];
    expect(marks.map((m) => m.textContent)).toEqual(["Amos Reed"]);
    expect(container.querySelector("blockquote")!.textContent).toBe(text);
    expect(marks[0].previousSibling!.textContent).toBe("Amos Reed, b. 1800. Ida Reed. ");
  });

  it("reads the focus in characters, as the server counts them", () => {
    const text = "\u{1D504} Amos Reed.";
    const { container } = render(<Quote quote={{ scan: "068", label: "68", text, marks: ["Amos Reed"],
      focus: [2, 11], caption: null }} />);
    expect([...container.querySelectorAll("mark")].map((m) => m.textContent)).toEqual(["Amos Reed"]);
  });

  it("draws no empty paper when the page gave no lines", () => {
    const empty = { scan: "060", label: "60", text: "", marks: ["Oscar"], caption: null };
    expect(render(<Quote quote={empty} />).container.innerHTML).toBe("");
    const { container } = render(<Quote quote={{ ...empty, caption: { name: "Oscar Fenwick", line: "" } }} />);
    expect(container.querySelector("blockquote")).toBeNull();
    expect(container.querySelector("figcaption")!.textContent).toBe("Oscar Fenwick ");
  });
});
