// SPDX-License-Identifier: AGPL-3.0-only
import { expect, test, type Page } from "@playwright/test";

function recordPolicyViolations(page: Page): string[] {
  const violations: string[] = [];
  page.on("console", (message) => {
    if (/Content Security Policy/i.test(message.text())) {
      violations.push(message.text());
    }
  });
  return violations;
}

test("the dashboard reflects the live API", async ({ page, request }) => {
  const violations = recordPolicyViolations(page);
  const ready = await request.get("/api/v1/ready");
  const expected = process.env.ARGUS_E2E_DEGRADED === "1" ? 503 : 200;
  expect(ready.status()).toBe(expected);
  const version = await request.get("/api/v1/version");
  expect(version.ok()).toBeTruthy();

  await page.goto("/");
  await expect(page.getByRole("heading", { name: "Overview" })).toBeVisible();
  await expect(
    page.getByText(expected === 200 ? "Operational" : "Degraded"),
  ).toBeVisible();
  await expect(
    page.getByText(`Application version · ${(await version.json()).version}`),
  ).toBeVisible();
  await page.getByRole("link", { name: "Assets" }).click();
  await expect(
    page.getByRole("heading", { name: "In development" }),
  ).toBeVisible();
  expect(violations).toEqual([]);
});

test("mobile navigation and preferences work", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/");
  await page.getByRole("button", { name: "Switch colour theme" }).click();
  await page.getByRole("combobox", { name: "Language" }).click();
  await page.getByRole("option", { name: "Deutsch" }).click();
  await page.getByRole("button", { name: "Navigation öffnen" }).click();
  await page.getByRole("link", { name: "KI-Assistent" }).click();
  await expect(
    page.getByRole("heading", { name: "ARGUS Copilot" }),
  ).toBeVisible();
  await page.reload();
  await expect(page.locator("html")).toHaveAttribute("lang", "de");
  expect(await page.evaluate(() => localStorage.getItem("argus.theme"))).toBe(
    "light",
  );
});

test("Swagger UI loads from the gateway without a CDN", async ({ page }) => {
  const violations = recordPolicyViolations(page);
  await page.goto("/api/v1/docs");
  await expect(page.getByRole("heading", { name: /^ARGUS API/ })).toBeVisible();
  await expect(page.getByText("/api/v1/health", { exact: true })).toBeVisible();
  expect(violations).toEqual([]);
});
