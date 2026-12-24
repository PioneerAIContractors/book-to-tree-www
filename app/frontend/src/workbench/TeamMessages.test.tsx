import { fireEvent, screen, waitFor, within } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { api } from "../api";
import { ANSWERED_MESSAGE, BUILT, UID, WAITING_MESSAGE, WORKBENCH } from "../test/fixtures";
import { expectOwnerWords } from "../test/ownerWords";
import { renderApp, where } from "../test/render";

let messages: ReturnType<typeof vi.spyOn>;

beforeEach(() => {
  vi.spyOn(api, "workbench").mockResolvedValue({ ...WORKBENCH, messages: 1 });
  vi.spyOn(api, "search").mockResolvedValue({ total: 0, people: [], build: BUILT });
  messages = vi.spyOn(api, "messages").mockResolvedValue({ messages: [WAITING_MESSAGE, ANSWERED_MESSAGE], build: BUILT });
});
afterEach(() => vi.restoreAllMocks());

const item = (text: string) => screen.getByText(text).closest("li")!;

describe("Messages from the owner", () => {
  it("lists the messages waiting for an answer first, each with the person and page to open", async () => {
    const { container } = renderApp(`/books/${UID}/messages`, { team: true });
    expect(await screen.findByRole("heading", { name: "Messages from the owner" })).toBeInTheDocument();
    const heads = screen.getAllByRole("heading", { level: 2 }).map((h) => h.textContent);
    expect(heads).toEqual(["Waiting for an answer", "Answered"]);
    const waiting = item(WAITING_MESSAGE.text);
    expect(within(waiting).getByRole("link", { name: "Oscar Fenwick" })).toHaveAttribute("href", `/books/${UID}/people/G1`);
    expect(within(waiting).getByRole("link", { name: "page 47" })).toHaveAttribute("href", `/books/${UID}/book/047`);
    expect(within(waiting).getByRole("textbox", { name: "What we did" })).toHaveValue("");
    expect(within(waiting).getByRole("button", { name: "Mark answered" })).toBeDisabled();
    const answered = item(ANSWERED_MESSAGE.text);
    expect(answered.textContent).toContain("Added Nell Pell as Ada's daughter.");
    expect(within(answered).queryByRole("textbox")).not.toBeInTheDocument();
    expectOwnerWords(container);
  });

  it("Mark answered sends what we did, and the list and the count read again", async () => {
    const answer = vi.spyOn(api, "answer").mockResolvedValue({
      message: { ...WAITING_MESSAGE, answeredAt: "2026-12-24T10:00:00Z", note: "Fixed his mother." }, build: BUILT });
    renderApp(`/books/${UID}/messages`, { team: true });
    const box = await screen.findByRole("textbox", { name: "What we did" });
    fireEvent.change(box, { target: { value: "Fixed his mother." } });
    const [readsBefore, countsBefore] = [messages.mock.calls.length, vi.mocked(api.workbench).mock.calls.length];
    fireEvent.click(screen.getByRole("button", { name: "Mark answered" }));
    await waitFor(() => expect(answer).toHaveBeenCalledWith(UID, "m1", "Fixed his mother."));
    await waitFor(() => expect(messages.mock.calls.length).toBeGreaterThan(readsBefore));
    expect(vi.mocked(api.workbench).mock.calls.length).toBeGreaterThan(countsBefore);
  });

  it("a refused answer says why and keeps the words", async () => {
    vi.spyOn(api, "answer").mockRejectedValue(new Error("offline"));
    renderApp(`/books/${UID}/messages`, { team: true });
    const box = await screen.findByRole("textbox", { name: "What we did" });
    fireEvent.change(box, { target: { value: "Fixed it." } });
    fireEvent.click(screen.getByRole("button", { name: "Mark answered" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("Something went wrong. Please try again.");
    expect(box).toHaveValue("Fixed it.");
  });

  it("an answer can be changed", async () => {
    const answer = vi.spyOn(api, "answer").mockResolvedValue({ message: ANSWERED_MESSAGE, build: BUILT });
    renderApp(`/books/${UID}/messages`, { team: true });
    await screen.findByText(ANSWERED_MESSAGE.text);
    fireEvent.click(within(item(ANSWERED_MESSAGE.text)).getByRole("button", { name: "Change the answer" }));
    const box = within(item(ANSWERED_MESSAGE.text)).getByRole("textbox", { name: "What we did" });
    expect(box).toHaveValue(ANSWERED_MESSAGE.note);
    fireEvent.change(box, { target: { value: "Added Nell Pell." } });
    fireEvent.click(within(item(ANSWERED_MESSAGE.text)).getByRole("button", { name: "Change the answer" }));
    await waitFor(() => expect(answer).toHaveBeenCalledWith(UID, "m2", "Added Nell Pell."));
  });

  it("says so when the owner has sent nothing", async () => {
    messages.mockResolvedValue({ messages: [], build: BUILT });
    renderApp(`/books/${UID}/messages`, { team: true });
    expect(await screen.findByText("The owner has not sent a message yet.")).toBeInTheDocument();
  });

  it("the team strip links here with the number waiting", async () => {
    renderApp(`/books/${UID}`, { team: true });
    fireEvent.click(await screen.findByRole("link", { name: "Messages from the owner (1 waiting)" }));
    await waitFor(() => expect(where()).toBe(`/books/${UID}/messages`));
  });

  it("an owner who comes here reads their own messages, with nothing to answer", async () => {
    const { container } = renderApp(`/books/${UID}/messages`);
    expect(await screen.findByRole("heading", { name: "Your messages to our team" })).toBeInTheDocument();
    expect(screen.getByText("Our team has it.")).toBeInTheDocument();
    expect(screen.queryByRole("textbox")).not.toBeInTheDocument();
    expectOwnerWords(container);
  });
});
