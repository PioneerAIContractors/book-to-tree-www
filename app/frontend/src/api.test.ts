import { describe, expect, it, vi } from "vitest";
import { ApiError } from "@/ApiError";
import { CustomerApi } from "./api";

const ok = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status });

describe("CustomerApi", () => {
  it("sends the write header and same-origin credentials on a post", async () => {
    const f = vi.fn().mockResolvedValue(ok({}));
    await new CustomerApi(f).open("k");
    const [url, init] = f.mock.calls[0];
    expect(url).toBe("/api/open");
    expect(init.method).toBe("POST");
    expect(init.credentials).toBe("same-origin");
    expect(init.headers["X-Book2tree"]).toBe("1");
    expect(JSON.parse(init.body)).toEqual({ key: "k" });
  });

  it("sends no write header on a read", async () => {
    const f = vi.fn().mockResolvedValue(ok({ total: 0, people: [] }));
    await new CustomerApi(f).search("u1", "Oscar Fen", { offset: 50 });
    const [url, init] = f.mock.calls[0];
    expect(url).toBe("/api/books/u1/search?q=Oscar+Fen&offset=50");
    expect(init.credentials).toBe("same-origin");
    expect(init.headers["X-Book2tree"]).toBeUndefined();
  });

  it("throws the server's detail, and keeps the body for the dependents", async () => {
    const body = { detail: "Undoing this also undoes 1 later change that depends on it.", dependents: [{ seq: 3 }] };
    const f = vi.fn().mockResolvedValue(ok(body, 409));
    const err = await new CustomerApi(f).undo("u1", 2, false).catch((e) => e);
    expect(err).toBeInstanceOf(ApiError);
    expect(err.status).toBe(409);
    expect(err.message).toBe(body.detail);
    expect(err.body).toEqual(body);
    expect(JSON.parse(f.mock.calls[0][1].body)).toEqual({ withDependents: false });
  });

  it("names a failure that carried no words", async () => {
    const f = vi.fn().mockResolvedValue(new Response("<html>bad gateway</html>", { status: 502 }));
    const err = await new CustomerApi(f).me().catch((e) => e);
    expect(err).toBeInstanceOf(ApiError);
    expect(err.status).toBe(502);
    expect(err.body).toBeNull();
    expect(err.detail).toBe("Something went wrong. Please try again.");
    expect(err.message).toBe("Something went wrong. Please try again.");
  });

  it("writes each route's path", async () => {
    const f = vi.fn().mockImplementation(() => Promise.resolve(ok({})));
    const api = new CustomerApi(f);
    await api.change("u1", "leave_out", { people: ["P1"] }, "k1");
    await api.message("u1", { text: "hi", person: "P1" });
    await api.together("u1", { after: "50" });
    await api.compare("u1", "A", "B");
    await api.page("u1", "047");
    const urls = f.mock.calls.map((c) => c[0]);
    expect(urls).toEqual(["/api/books/u1/changes", "/api/books/u1/messages", "/api/books/u1/together?after=50",
      "/api/books/u1/compare?a=A&b=B", "/api/books/u1/pages/047"]);
    expect(JSON.parse(f.mock.calls[0][1].body)).toEqual({ kind: "leave_out", params: { people: ["P1"] }, item: "k1" });
  });

  it("makes links without asking the server", () => {
    const f = vi.fn();
    const api = new CustomerApi(f);
    expect(api.imageUrl("u1", "047", "full")).toBe("/api/books/u1/pages/047/image?variant=full");
    expect(api.fileUrl("u1")).toBe("/api/books/u1/files/gedcom");
    expect(f).not.toHaveBeenCalled();
  });
});
