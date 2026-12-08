// SPDX-License-Identifier: AGPL-3.0-only
import { defineConfig, devices } from "@playwright/test";

export default defineConfig({
  testDir: "./e2e",
  forbidOnly: Boolean(process.env.CI),
  use: {
    baseURL: process.env.ARGUS_E2E_URL ?? "http://127.0.0.1:8080",
    ...devices["Desktop Chrome"],
    trace: "retain-on-failure",
  },
});
