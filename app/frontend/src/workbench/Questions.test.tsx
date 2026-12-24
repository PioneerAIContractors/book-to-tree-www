import { fireEvent, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { UID } from "../test/fixtures";
import { expectOwnerWords } from "../test/ownerWords";
import { personApi } from "../test/personApi";
import { renderApp, where } from "../test/render";

afterEach(() => vi.restoreAllMocks());

describe("Questions", () => {
  it("names the question and the family at question 1", async () => {
    personApi();
    const { container } = renderApp(`/books/${UID}/people/G1/questions/1`);
    expect(await screen.findByText("Question 1 of 2 \u00b7 about Oscar Fenwick's family")).toBeInTheDocument();
    expect(screen.getByRole("heading", { name: "Is this the same person?" })).toBeInTheDocument();
    expectOwnerWords(container);
  });

  it("opens the next question after an answer, and after a skip", async () => {
    const { change } = personApi();
    renderApp(`/books/${UID}/people/G1/questions/1`);
    fireEvent.click(await screen.findByRole("button", { name: "No, two people" }));
    await waitFor(() => expect(where()).toBe(`/books/${UID}/people/G1/questions/2`));
    expect(await screen.findByText("Question 2 of 2 \u00b7 about Oscar Fenwick's family")).toBeInTheDocument();
    expect(change).toHaveBeenCalledTimes(1);
  });

  it("after the last, the person opens again", async () => {
    const { change } = personApi();
    renderApp(`/books/${UID}/people/G1/questions/2`);
    fireEvent.click(await screen.findByRole("button", { name: "Not sure, skip" }));
    await waitFor(() => expect(where()).toBe(`/books/${UID}/people/G1`));
    expect(change).not.toHaveBeenCalled();
  });

  it("a skip at question 1 opens question 2", async () => {
    personApi();
    renderApp(`/books/${UID}/people/G1/questions/1`);
    fireEvent.click(await screen.findByRole("button", { name: "Not sure, skip" }));
    await waitFor(() => expect(where()).toBe(`/books/${UID}/people/G1/questions/2`));
  });

  it("Back to Oscar opens the person", async () => {
    personApi();
    renderApp(`/books/${UID}/people/G1/questions/1`);
    fireEvent.click(await screen.findByRole("link", { name: "\u2039 Back to Oscar" }));
    await waitFor(() => expect(where()).toBe(`/books/${UID}/people/G1`));
  });
});
