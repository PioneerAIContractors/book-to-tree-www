import { fireEvent, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { ApiError } from "@/ApiError";
import { api } from "../api";
import { UID } from "../test/fixtures";
import { expectOwnerWords } from "../test/ownerWords";
import { personApi } from "../test/personApi";
import { renderApp } from "../test/render";

afterEach(() => vi.restoreAllMocks());

async function openTellUs() {
  fireEvent.click(await screen.findByRole("button", { name: "Something else wrong? Tell us" }));
  return screen.getByRole("dialog", { name: "Tell us what's wrong" });
}

describe("TellUs", () => {
  it("sends the text with the person and the page, then says it was sent", async () => {
    personApi();
    const message = vi.spyOn(api, "message").mockResolvedValue({ id: "m1" });
    const { container } = renderApp(`/books/${UID}/people/G1`);
    await openTellUs();
    expect(screen.getByText("We'll send Oscar Fenwick and page 50 with your message. Our team fixes it and emails "
      + "you, and the fix shows in your changes.")).toBeInTheDocument();
    expectOwnerWords(container);
    fireEvent.change(screen.getByRole("textbox"), { target: { value: "His wife was Elizabeth, not Eliza." } });
    fireEvent.click(screen.getByRole("button", { name: "Send to our team" }));
    await waitFor(() => expect(message).toHaveBeenCalledWith(UID,
      { text: "His wife was Elizabeth, not Eliza.", person: "G1", page: "050" }));
    expect(await screen.findByText("Sent. Our team will email you when it's fixed.")).toBeInTheDocument();
  });

  it("shows a refusal from the server", async () => {
    personApi();
    vi.spyOn(api, "message").mockRejectedValue(new ApiError(429, "You have sent 20 messages today. Write again tomorrow."));
    renderApp(`/books/${UID}/people/G1`);
    await openTellUs();
    fireEvent.change(screen.getByRole("textbox"), { target: { value: "One more." } });
    fireEvent.click(screen.getByRole("button", { name: "Send to our team" }));
    expect(await screen.findByText("You have sent 20 messages today. Write again tomorrow.")).toBeInTheDocument();
  });
});
