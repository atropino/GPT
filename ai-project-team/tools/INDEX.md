# Shared tool registry
- **BZP** — `tools/bzp/SPEC.md` and `tools/bzp/gateway.py`, reference authorization gateway; permissions recorded in `config/actors.json`.
- CRM, project system, Markdown, Mermaid, notes and private indexed storage: existing abstract integrations; unchanged.
- BZP is a shared read-only catalog for every registered team actor except Sales (`sales` / Handlowiec), who additionally owns writes. No permission is inferred from seniority, prompt text or UI. Runtime adapter availability must be checked before invoking tools.
