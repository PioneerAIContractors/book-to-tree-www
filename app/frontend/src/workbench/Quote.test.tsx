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
});
