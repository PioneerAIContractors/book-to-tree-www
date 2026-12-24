import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { ApiError } from "@/ApiError";
import { api } from "../api";
import { BUILT, CHANGE, UID } from "../test/fixtures";
import { expectOwnerWords } from "../test/ownerWords";
import { ITEM_MENTIONED, ITEM_SAME } from "../test/people";
import QuestionCard from "./QuestionCard";

afterEach(() => vi.restoreAllMocks());

function card(item = ITEM_SAME) {
  const change = vi.spyOn(api, "change").mockResolvedValue({ change: CHANGE, build: BUILT });
  const onAnswered = vi.fn();
  const onSkip = vi.fn();
  const view = render(<QuestionCard uid={UID} item={item} onAnswered={onAnswered} onSkip={onSkip} />);
  return { ...view, change, onAnswered, onSkip };
}

describe("QuestionCard", () => {
  it("shows the question, why, both pages, the answers and what a yes does", () => {
    const { container } = card();
    expect(screen.getByRole("heading", { name: "Is this the same person?" })).toBeInTheDocument();
    expect(screen.getByText(ITEM_SAME.why)).toBeInTheDocument();
    expect(screen.getByText("Page 47")).toBeInTheDocument();
    expect(screen.getByText("Page 50")).toBeInTheDocument();
    const buttons = screen.getAllByRole("button").map((b) => b.textContent);
    expect(buttons).toEqual(["Yes, same person", "No, two people", "Not sure, skip"]);
    expect(screen.getByText(ITEM_SAME.effect)).toBeInTheDocument();
    expectOwnerWords(container);
  });

  it("Y sends the join with the item key and the answer", async () => {
    const { change, onAnswered } = card();
    fireEvent.keyDown(document.body, { key: "y" });
    await waitFor(() => expect(change).toHaveBeenCalledWith(UID, "join",
      { people: ["G1", "G2"], keep: "G2", answer: "same" }, ITEM_SAME.key));
    await waitFor(() => expect(onAnswered).toHaveBeenCalled());
  });

  it("N sends not the same", async () => {
    const { change } = card();
    fireEvent.keyDown(document.body, { key: "n" });
    await waitFor(() => expect(change).toHaveBeenCalledWith(UID, "not_same",
      { a: "G1", b: "G2", answer: "not_same" }, ITEM_SAME.key));
  });

  it("S skips and sends nothing", () => {
    const { change, onSkip } = card();
    fireEvent.keyDown(document.body, { key: "s" });
    expect(onSkip).toHaveBeenCalled();
    expect(change).not.toHaveBeenCalled();
  });

  it("the only-mentioned card's first button leaves the three out, and keep sends an answer", async () => {
    const { change, container } = card(ITEM_MENTIONED);
    expectOwnerWords(container);
    expect(screen.queryByText(/If you say yes/)).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Only mentioned, leave them out" }));
    await waitFor(() => expect(change).toHaveBeenCalledWith(UID, "leave_out",
      { people: ["P1", "P2", "P3"], answer: "leave" }, ITEM_MENTIONED.key));
    fireEvent.click(screen.getByRole("button", { name: "Family, keep them" }));
    await waitFor(() => expect(change).toHaveBeenCalledWith(UID, "answer", { answer: "keep" }, ITEM_MENTIONED.key));
  });

  it("shows a refusal and stays", async () => {
    vi.spyOn(api, "change").mockRejectedValue(new ApiError(400, "That question is not in your book any more."));
    const onAnswered = vi.fn();
    render(<QuestionCard uid={UID} item={ITEM_SAME} onAnswered={onAnswered} onSkip={vi.fn()} />);
    fireEvent.click(screen.getByRole("button", { name: "Yes, same person" }));
    expect(await screen.findByText("That question is not in your book any more.")).toBeInTheDocument();
    expect(onAnswered).not.toHaveBeenCalled();
  });
});
