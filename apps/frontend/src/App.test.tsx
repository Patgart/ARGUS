// SPDX-License-Identifier: AGPL-3.0-only
import "@testing-library/jest-dom/vitest";
import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { App } from "./App";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
  window.location.hash = "";
  window.localStorage.clear();
});

function fakePlatform(status: "ready" | "degraded") {
  vi.stubGlobal(
    "fetch",
    vi.fn(async (url: string) => {
      if (url.endsWith("/ready")) {
        return Response.json(
          {
            status,
            checks: {
              database: "ok",
              schema: "ok",
              broker: "ok",
              cache: status === "ready" ? "ok" : "unavailable",
            },
          },
          { status: status === "ready" ? 200 : 503 },
        );
      }
      return Response.json(
        url.endsWith("/version") ? { version: "0.1.0" } : { status: "ok" },
      );
    }),
  );
}

describe("ARGUS", () => {
  it("renders a live status and version from the API contract", async () => {
    fakePlatform("ready");
    render(<App />);
    expect(await screen.findByText("Operational")).toBeInTheDocument();
    expect(screen.getByText("Application version · 0.1.0")).toBeInTheDocument();
  });

  it("displays degraded readiness from a 503 response", async () => {
    fakePlatform("degraded");
    render(<App />);
    expect(await screen.findByText("Degraded")).toBeInTheDocument();
    expect(screen.getByText("Unavailable")).toBeInTheDocument();
  });

  it("shows a retry action after a transport failure", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new Error("network")));
    render(<App />);
    expect(await screen.findByRole("alert")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Try again" })).toBeEnabled();
  });

  it("restores locale and displays a placeholder for a deep link", () => {
    window.localStorage.setItem("argus.locale", "de");
    window.location.hash = "#/assets";
    render(<App />);
    expect(screen.getByRole("heading", { name: "Assets" })).toBeInTheDocument();
    expect(
      screen.getByRole("heading", { name: "In Entwicklung" }),
    ).toBeInTheDocument();
  });
});
