# Windows and WSL2

Run `wsl --status` and `wsl --list --verbose`. Enable CPU virtualisation and install or update WSL 2 from an administrator PowerShell. A first installation can require a restart. Install Docker Desktop using its WSL 2 backend, then verify both `docker version` and `docker compose version` with the engine running.

Use PowerShell 7 in the checkout. Run `./scripts/init-env.ps1` once, then `docker compose -f compose.yml -f compose.dev.yml up -d --build --wait`. If source bind mounts reload slowly, use an existing WSL2 Linux checkout on the Linux filesystem and enable Docker Desktop WSL integration for that distribution.

- [Microsoft WSL installation](https://learn.microsoft.com/windows/wsl/install)
- [Docker Desktop Windows installation](https://docs.docker.com/desktop/setup/install/windows-install/)
- [Docker Desktop WSL integration](https://docs.docker.com/desktop/features/wsl/)
