// Vitest setup: jest-dom's matchers, a clean document between tests, and every render a StrictMode render,
// because main.tsx renders the app in <StrictMode> (an effect that runs twice in production's dev build must
// run twice here too).
import "@testing-library/jest-dom/vitest";
import { afterEach } from "vitest";
import { cleanup, configure } from "@testing-library/react";

// jsdom lays nothing out, so it has no scrollIntoView.
if (typeof Element.prototype.scrollIntoView !== "function") {
  Element.prototype.scrollIntoView = () => {};
}

afterEach(() => {
  cleanup();
});

configure({ reactStrictMode: true, asyncUtilTimeout: 5_000 });
