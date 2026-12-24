/** A refusal from the workbench's API that keeps what the server said.
 *
 *  `detail` is the body's `detail` when it is a string, else a sentence of our own; `message` is the same text,
 *  so a screen can show either. `body` is the parsed body, or null when it was not JSON (a proxy's error page):
 *  undo reads the `dependents` of a 409 from it. */
export class ApiError extends Error {
  readonly status: number;
  readonly detail: string;
  readonly body: unknown;

  constructor(status: number, detail: string, body: unknown = null) {
    super(detail);
    this.name = "ApiError";
    this.status = status;
    this.detail = detail;
    this.body = body;
    Object.setPrototypeOf(this, ApiError.prototype);
  }
}
