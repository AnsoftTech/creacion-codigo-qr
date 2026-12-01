# CLAUDE.md — creacion-codigo-qr

QR code generator (Python CLI).

## Ecosystem

- Governed from `gov-cfg-ecosystem-workspace` (GitHub `AnsoftTech/gov-cfg-ecosystem-workspace`): rules in its `AGENTS.md`, catalog `mani.yaml`, contracts in `contratos/`. Running Claude from the ecosystem root loads those rules plus the shared skills and agents in its `.claude/`. If this repo is opened alone, read that `AGENTS.md` first.
- Language: talk to the user in Spanish; code, identifiers, commits and new docs in English.
- Contract: no public API (CLI). If it becomes a service, design its contract first.
- Skills: `clean-code`, `backend-python`.
- Agents: `backend-developer`.
- Branches (EST-GOV-002): work branches start from `develop` (created 2026-12-01); `develop` → `staging` → `main` with merge commits; merged work branches are deleted. Trunks are being adopted gradually: if `staging` does not exist yet, ask before promoting.
- Tests: no `env.TEST_CMD` yet; add `pytest` in `mani.yaml` when tests exist.
