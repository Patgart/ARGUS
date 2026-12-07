// SPDX-License-Identifier: AGPL-3.0-only
import { Component, useEffect, useState, type ReactNode } from "react";
import {
  Alert,
  Box,
  Button,
  CssBaseline,
  Drawer,
  IconButton,
  Link,
  List,
  ListItemButton,
  ListItemIcon,
  ListItemText,
  MenuItem,
  Paper,
  Stack,
  TextField,
  ThemeProvider,
  Typography,
  createTheme,
} from "@mui/material";
import {
  AccountTreeOutlined,
  AdminPanelSettingsOutlined,
  AnalyticsOutlined,
  AutoAwesomeOutlined,
  BugReportOutlined,
  DarkModeOutlined,
  DashboardOutlined,
  HubOutlined,
  Inventory2Outlined,
  LightModeOutlined,
  MenuOutlined,
  PolicyOutlined,
  SecurityOutlined,
  TaskAltOutlined,
} from "@mui/icons-material";
import { Overview } from "./Overview";
import { copy, sections, type Copy, type Locale, type Section } from "./locale";

const width = 246;
const icons = {
  overview: DashboardOutlined,
  assets: Inventory2Outlined,
  vulnerabilities: BugReportOutlined,
  exposure: AccountTreeOutlined,
  assessments: PolicyOutlined,
  remediation: TaskAltOutlined,
  intelligence: AnalyticsOutlined,
  copilot: AutoAwesomeOutlined,
  integrations: HubOutlined,
  administration: AdminPanelSettingsOutlined,
};
const light = createTheme({
  palette: {
    mode: "light",
    primary: { main: "#234fa7" },
    background: { default: "#f3f6fb", paper: "#ffffff" },
  },
  typography: {
    fontFamily: '"Segoe UI", system-ui, sans-serif',
    h3: { fontWeight: 700, fontSize: "2.3rem" },
  },
  shape: { borderRadius: 8 },
});
const dark = createTheme({
  palette: {
    mode: "dark",
    primary: { main: "#8babff" },
    background: { default: "#101722", paper: "#172130" },
  },
  typography: light.typography,
  shape: light.shape,
});

function readSection(): Section {
  return (
    sections.find((key) => window.location.hash === `#/${key}`) ?? "overview"
  );
}

function preference(key: string) {
  try {
    return window.localStorage.getItem(`argus.${key}`);
  } catch {
    return null;
  }
}

function persist(key: string, value: string) {
  try {
    window.localStorage.setItem(`argus.${key}`, value);
  } catch {
    // The preference remains usable for the current page.
  }
}

class ErrorBoundary extends Component<
  { children: ReactNode; text: Copy },
  { failed: boolean }
> {
  state = { failed: false };
  static getDerivedStateFromError() {
    return { failed: true };
  }
  render() {
    if (this.state.failed) {
      return (
        <Alert
          severity="error"
          action={
            <Button onClick={() => window.location.reload()}>
              {this.props.text.reload}
            </Button>
          }
        >
          {this.props.text.unexpected}
        </Alert>
      );
    }
    return this.props.children;
  }
}

export function App() {
  const [locale, setLocale] = useState<Locale>(() =>
    preference("locale") === "de" ? "de" : "en",
  );
  const [mode, setMode] = useState(() =>
    preference("theme") === "light" ? "light" : "dark",
  );
  const [section, setSection] = useState(readSection);
  const [drawer, setDrawer] = useState(false);
  const text = copy[locale];

  useEffect(() => {
    function navigate() {
      setSection(readSection());
      setDrawer(false);
    }
    window.addEventListener("hashchange", navigate);
    return () => window.removeEventListener("hashchange", navigate);
  }, []);
  useEffect(() => {
    document.documentElement.lang = locale;
    document.title = `ARGUS | ${text[section]}`;
    persist("locale", locale);
  }, [locale, section, text]);
  useEffect(() => persist("theme", mode), [mode]);

  const navigation = (
    <Stack
      component="nav"
      aria-label={text.mainNavigation}
      sx={{ height: "100%", p: 2 }}
    >
      <Stack
        direction="row"
        spacing={1.5}
        sx={{ px: 1, py: 2, alignItems: "center" }}
      >
        <SecurityOutlined color="primary" fontSize="large" aria-hidden="true" />
        <Box>
          <Typography
            variant="h6"
            sx={{ letterSpacing: ".12em", lineHeight: 1.3, fontWeight: 800 }}
          >
            ARGUS
          </Typography>
          <Typography variant="caption" color="text.secondary">
            {text.workspace}
          </Typography>
        </Box>
      </Stack>
      <List sx={{ py: 2, flex: 1 }}>
        {sections.map((key) => {
          const Icon = icons[key];
          return (
            <ListItemButton
              key={key}
              component="a"
              href={`#/${key}`}
              selected={key === section}
              aria-current={key === section ? "page" : undefined}
              onClick={() => setDrawer(false)}
              sx={{ borderRadius: 1, mb: 0.5 }}
            >
              <ListItemIcon sx={{ minWidth: 34 }}>
                <Icon fontSize="small" />
              </ListItemIcon>
              <ListItemText
                primary={text[key]}
                slotProps={{ primary: { variant: "body2" } }}
              />
            </ListItemButton>
          );
        })}
      </List>
      <Link
        href="/api/v1/docs"
        sx={{ mx: 1, mb: 1 }}
        color="text.secondary"
        variant="body2"
      >
        {text.apiDocs}
      </Link>
    </Stack>
  );

  return (
    <ThemeProvider theme={mode === "dark" ? dark : light}>
      <CssBaseline />
      <ErrorBoundary text={text}>
        <Link
          href="#main"
          onClick={(event) => {
            event.preventDefault();
            document.getElementById("main")?.focus();
          }}
          sx={{
            position: "fixed",
            left: -1000,
            zIndex: 1500,
            "&:focus": { left: 16, top: 16, p: 1, bgcolor: "background.paper" },
          }}
        >
          {text.skip}
        </Link>
        <Box sx={{ display: "flex", minHeight: "100dvh" }}>
          <Drawer
            variant="permanent"
            sx={{
              display: { xs: "none", md: "block" },
              width,
              "& .MuiDrawer-paper": { width },
            }}
          >
            {navigation}
          </Drawer>
          <Drawer
            open={drawer}
            onClose={() => setDrawer(false)}
            sx={{ display: { md: "none" }, "& .MuiDrawer-paper": { width } }}
          >
            {navigation}
          </Drawer>
          <Box sx={{ flex: 1, minWidth: 0 }}>
            <Stack
              component="header"
              direction="row"
              sx={{
                alignItems: "center",
                gap: 1,
                px: { xs: 2, md: 4 },
                py: 1.5,
                borderBottom: 1,
                borderColor: "divider",
                bgcolor: "background.paper",
              }}
            >
              <IconButton
                aria-label={drawer ? text.closeMenu : text.openMenu}
                aria-expanded={drawer}
                onClick={() => setDrawer(!drawer)}
                sx={{ display: { md: "none" } }}
              >
                <MenuOutlined />
              </IconButton>
              <Box sx={{ flexGrow: 1 }} />
              <TextField
                select
                size="small"
                label={text.language}
                value={locale}
                onChange={(event) =>
                  setLocale(event.target.value === "de" ? "de" : "en")
                }
              >
                <MenuItem value="en">English</MenuItem>
                <MenuItem value="de">Deutsch</MenuItem>
              </TextField>
              <IconButton
                aria-label={text.theme}
                onClick={() => setMode(mode === "dark" ? "light" : "dark")}
              >
                {mode === "dark" ? <LightModeOutlined /> : <DarkModeOutlined />}
              </IconButton>
            </Stack>
            <Box
              component="main"
              id="main"
              tabIndex={-1}
              sx={{ mx: "auto", maxWidth: 1260, p: { xs: 2, md: 4 } }}
            >
              {section === "overview" ? (
                <Overview text={text} locale={locale} />
              ) : (
                <Stack spacing={3}>
                  <Typography component="h1" variant="h3">
                    {section === "copilot" ? "ARGUS Copilot" : text[section]}
                  </Typography>
                  <Paper variant="outlined" sx={{ p: 3 }}>
                    <Typography component="h2" variant="h6" gutterBottom>
                      {text.inDevelopment}
                    </Typography>
                    <Typography color="text.secondary">
                      {text.placeholder}
                    </Typography>
                  </Paper>
                </Stack>
              )}
            </Box>
          </Box>
        </Box>
      </ErrorBoundary>
    </ThemeProvider>
  );
}
