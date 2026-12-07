// SPDX-License-Identifier: AGPL-3.0-only
import { useEffect, useState } from "react";
import {
  Alert,
  Box,
  Button,
  Chip,
  CircularProgress,
  Paper,
  Stack,
  Typography,
} from "@mui/material";
import {
  ApiOutlined,
  Cached,
  DnsOutlined,
  LayersOutlined,
  SchemaOutlined,
  StorageOutlined,
} from "@mui/icons-material";
import { dependencies, platformStatus, type PlatformStatus } from "./api";
import type { Copy, Locale } from "./locale";

const icons = {
  api: ApiOutlined,
  database: StorageOutlined,
  schema: SchemaOutlined,
  broker: LayersOutlined,
  cache: DnsOutlined,
};
const services = ["api", ...dependencies] as const;

type Result =
  | { state: "loading" }
  | { state: "error" }
  | { state: "success"; data: PlatformStatus };

export function Overview({ text, locale }: { text: Copy; locale: Locale }) {
  const [result, setResult] = useState<Result>({ state: "loading" });
  const [refresh, setRefresh] = useState(0);

  useEffect(() => {
    let controller: AbortController | undefined;
    function load() {
      controller?.abort();
      const request = new AbortController();
      controller = request;
      void platformStatus(request.signal)
        .then((data) => {
          if (!request.signal.aborted) setResult({ state: "success", data });
        })
        .catch(() => {
          if (!request.signal.aborted) setResult({ state: "error" });
        });
    }
    load();
    const timer = window.setInterval(load, 30000);
    return () => {
      controller?.abort();
      window.clearInterval(timer);
    };
  }, [refresh]);

  const reload = () => {
    setResult({ state: "loading" });
    setRefresh((value) => value + 1);
  };

  return (
    <Stack spacing={3}>
      <Stack
        direction={{ xs: "column", sm: "row" }}
        spacing={2}
        sx={{
          justifyContent: "space-between",
          alignItems: { sm: "flex-start" },
        }}
      >
        <Box>
          <Typography component="h1" variant="h3" gutterBottom>
            {text.overview}
          </Typography>
          <Typography color="text.secondary">{text.description}</Typography>
        </Box>
        <Button
          onClick={reload}
          disabled={result.state === "loading"}
          startIcon={<Cached />}
          variant="outlined"
          sx={{ alignSelf: "flex-start", flexShrink: 0 }}
        >
          {text.refresh}
        </Button>
      </Stack>

      <Paper variant="outlined" sx={{ p: { xs: 2, sm: 3 } }}>
        <Stack spacing={2.5}>
          <Stack
            direction="row"
            sx={{
              gap: 1,
              flexWrap: "wrap",
              alignItems: "center",
              justifyContent: "space-between",
            }}
          >
            <Typography component="h2" variant="h6">
              {text.platformStatus}
            </Typography>
            {result.state === "success" && (
              <Chip
                label={text[result.data.status]}
                color={result.data.status === "ready" ? "success" : "warning"}
                variant="outlined"
              />
            )}
          </Stack>
          {result.state === "loading" && (
            <Stack
              role="status"
              direction="row"
              spacing={2}
              sx={{ alignItems: "center" }}
            >
              <CircularProgress size={18} aria-hidden="true" />
              <Typography>{text.loading}</Typography>
            </Stack>
          )}
          {result.state === "error" && (
            <Alert
              severity="error"
              action={
                <Button color="inherit" onClick={reload}>
                  {text.retry}
                </Button>
              }
            >
              {text.unavailable}
            </Alert>
          )}
          {result.state === "success" && (
            <>
              <Box
                sx={{
                  display: "grid",
                  gap: 1.5,
                  gridTemplateColumns: {
                    xs: "1fr",
                    sm: "repeat(2, 1fr)",
                    lg: "repeat(5, 1fr)",
                  },
                }}
              >
                {services.map((key) => {
                  const Icon = icons[key];
                  const healthy =
                    key === "api" || result.data.checks[key] === "ok";
                  return (
                    <Paper
                      key={key}
                      variant="outlined"
                      sx={{ p: 2, bgcolor: "background.default" }}
                    >
                      <Icon color="primary" aria-hidden="true" />
                      <Typography variant="subtitle1">{text[key]}</Typography>
                      <Typography
                        variant="body2"
                        color={healthy ? "success.main" : "warning.main"}
                      >
                        {healthy ? text.ok : text.disconnected}
                      </Typography>
                    </Paper>
                  );
                })}
              </Box>
              <Stack
                direction={{ xs: "column", sm: "row" }}
                sx={{ gap: 1, justifyContent: "space-between" }}
              >
                <Typography variant="body2" color="text.secondary">
                  {text.version} · {result.data.version}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  {text.refreshed} ·{" "}
                  <time dateTime={result.data.checkedAt.toISOString()}>
                    {result.data.checkedAt.toLocaleTimeString(locale)}
                  </time>
                </Typography>
              </Stack>
            </>
          )}
        </Stack>
      </Paper>
    </Stack>
  );
}
