// SPDX-License-Identifier: AGPL-3.0-only
export const dependencies = ["database", "schema", "broker", "cache"] as const;
type Check = "ok" | "unavailable";

export interface PlatformStatus {
  version: string;
  status: "ready" | "degraded";
  checks: Record<(typeof dependencies)[number], Check>;
  checkedAt: Date;
}

async function request(
  endpoint: string,
  signal: AbortSignal,
  allowedStatus: number[] = [200],
): Promise<unknown> {
  const response = await fetch(`/api/v1/${endpoint}`, {
    signal,
    cache: "no-store",
  });
  if (!allowedStatus.includes(response.status)) {
    throw new Error("Unsuccessful API response");
  }
  return response.json();
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null;
}

function readCheck(checks: Record<string, unknown>, key: string): Check {
  const check = checks[key];
  if (check !== "ok" && check !== "unavailable") {
    throw new Error("Invalid readiness check");
  }
  return check;
}

export async function platformStatus(
  signal: AbortSignal,
): Promise<PlatformStatus> {
  const deadline = AbortSignal.any([signal, AbortSignal.timeout(7000)]);
  const [health, readiness, version] = await Promise.all([
    request("health", deadline),
    request("ready", deadline, [200, 503]),
    request("version", deadline),
  ]);
  if (
    !isRecord(health) ||
    health.status !== "ok" ||
    !isRecord(readiness) ||
    (readiness.status !== "ready" && readiness.status !== "degraded") ||
    !isRecord(readiness.checks) ||
    !isRecord(version) ||
    typeof version.version !== "string"
  ) {
    throw new Error("Invalid platform response");
  }
  return {
    version: version.version,
    status: readiness.status,
    checks: {
      database: readCheck(readiness.checks, "database"),
      schema: readCheck(readiness.checks, "schema"),
      broker: readCheck(readiness.checks, "broker"),
      cache: readCheck(readiness.checks, "cache"),
    },
    checkedAt: new Date(),
  };
}
