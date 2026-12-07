// SPDX-License-Identifier: AGPL-3.0-only
import { readdirSync, readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { resolve } from "node:path";
import react from "@vitejs/plugin-react";
import { defineConfig, type Plugin } from "vitest/config";

const require = createRequire(import.meta.url);
const swaggerFiles = {
  "swagger-ui-bundle.js": "text/javascript",
  "swagger-ui.css": "text/css",
};

type LockedPackage = {
  dev?: boolean;
  optional?: boolean;
  license?: string;
  version?: string;
};

function thirdPartyNotices(): string {
  const lock = JSON.parse(
    readFileSync(require.resolve("./package-lock.json"), "utf8"),
  ) as {
    packages: Record<string, LockedPackage>;
  };
  const notices: string[] = [];
  for (const [path, metadata] of Object.entries(lock.packages)) {
    if (!path || metadata.dev) continue;
    const directory = resolve(path);
    let names: string[];
    try {
      names = readdirSync(directory);
    } catch (error) {
      if (
        metadata.optional &&
        (error as NodeJS.ErrnoException).code === "ENOENT"
      )
        continue;
      throw error;
    }
    const texts = names
      .filter((name) => /^(licen[cs]e|notice|copying)([._-].*)?$/i.test(name))
      .sort()
      .map((name) => readFileSync(resolve(directory, name), "utf8"));
    notices.push(
      [
        `${path.split("node_modules/").at(-1)} ${metadata.version} · ${metadata.license ?? "see upstream"}`,
        ...texts,
      ].join("\n\n"),
    );
  }
  return notices.join(
    "\n\n----------------------------------------------------------------------------\n\n",
  );
}

function localSwagger(): Plugin {
  const sources = Object.entries(swaggerFiles).map(([name, type]) => ({
    name,
    type,
    source: readFileSync(require.resolve(`swagger-ui-dist/${name}`)),
  }));
  return {
    name: "local-swagger-ui",
    configureServer(server) {
      for (const { name, type, source } of sources) {
        server.middlewares.use(`/docs-assets/${name}`, (_request, response) => {
          response.setHeader("Content-Type", type);
          response.end(source);
        });
      }
    },
    generateBundle() {
      for (const { name, source } of sources) {
        this.emitFile({
          type: "asset",
          fileName: `docs-assets/${name}`,
          source,
        });
      }
      this.emitFile({
        type: "asset",
        fileName: "THIRD_PARTY_NOTICES.txt",
        source: thirdPartyNotices(),
      });
    },
  };
}

export default defineConfig({
  plugins: [react(), localSwagger()],
  server: {
    proxy: process.env.ARGUS_VITE_API_TARGET
      ? { "/api": process.env.ARGUS_VITE_API_TARGET }
      : undefined,
  },
  test: { environment: "jsdom", include: ["src/**/*.test.ts?(x)"] },
});
