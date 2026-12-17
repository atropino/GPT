# BZP — public procurement radar
Tool ID: bzp | Owner: sales (Handlowiec) | Contract: 1.0 | Status: reference gateway implemented; live backend not connected.

## Purpose
Integrate the existing Atropino BZP 0.1.7 application as the authoritative notice catalog for IT/ERP implementation, project/program management, PMO, rescue, oversight, audit, advisory and migration opportunities. Do not fork the application or recreate its database from this specification. Search and analysis only; never publish notices or submit tenders.

## Access
Every registered actor in the same team/tenant may list, search and read details, decisions, tags, selection, categories and sync status. Only sales may initiate synchronization and mutate decisions, hiding, tags, categories, rules, or run local recalculation and bulk protection. No other actor (including Administrator) may write. All agents may recommend changes via handoff to Sales; a recommendation is not an edit. Future actors inherit read only when registered by the trusted actor registry. UI hides/disables write controls but the gateway MUST enforce access before dispatch. Unknown actors, unverified identities, unknown operations, cross-tenant access and user-supplied identity/role/tenant are denied. Administrator infrastructure authority is separate from application writing; do not grant raw SQLite/file access to other agents.

## Operations
Read calls are served from the existing local snapshot; no external fetch, synchronization, retention, model learning or other BZP business-data mutation on GET/read.
- search: filters for view (selection, outside selection, all, saved, rejected, hidden, undecided), title/text, publication range, categories (= / !=), score, pagination (50 default), sort.
- get_notice: stable objectId; return source URL, title, issuer, location, notice number, CPV, publication date, deadline, score, tags, decision, visibility, protection, data timestamp.
- get_status: latest synchronization, coverage, errors, cooldown, next run, stale-data warning.
- get_rules, get_categories: read current catalog configuration.
Sales only:
- sync: date range; one job, idempotency key.
- set_decision: save / reject / clear.
- set_visibility: hide / restore.
- set_tags: replace manual tags, including empty list, or restore automatic.
- upsert_category, delete_category: deletion requires explicit confirmation.
- set_rules: update local selection query.
- recalculate: local matching/model recomputation.
- protect_all: explicit confirmation, no training from bulk action.
All mutations require idempotency; adapter validates types, values, tenant, optimistic concurrency where applicable; executes transactions, persists idempotency result atomically, records actor ID, action, timestamp, record reference and outcome in private audit. Never log full notice text or secrets. No generic SQL, filesystem, HTTP or configuration mutation operation exposed.

## Baseline behavior retained
Source: supplied Atropino BZP 0.1.7 project prompt. These are inherited project requirements, not newly verified UZP API documentation. Before connecting live API, verify UZP documentation and actual code.
- Public read endpoint: https://ezamowienia.gov.pl/mo-board/api/v1/notice; ContractNotice / SmallContractNotice; PublicationDateFrom/To, NoticeType, PageSize, SearchAfter; deduplicate by objectId; retain coverage and checkpoint. Respect current documented limits and use stricter of documented and baseline: >=3.1 seconds between calls, PageSize=100, single synchronization, on 403/429 stop and persist cooldown >=15 min or longer Retry-After. Do not bypass limitations.
- Default last 30 days; scheduled sync every 6h only while application runs, no competing per-agent sync. Existing service automatic synchronization is attributable to a Sales-authorized policy; housekeeping (retention) remains the original application lifecycle, not another agent's write right. No new autonomous service is enabled here.
- Preserve all notices in supported types; apply existing selection rules (direct/project/service/CPV/exclusions), local learning, automatic/manual tags, coverage, resume and dedup semantics. Local model score is not probability of winning; never automatically reject/hide.
- Retention: unprotected notices 30 days from first save; protected indefinitely until removed. Preserve technical IDs and training metadata. Existing deadline threshold based on last sync start (UTC, Europe/Warsaw rules); expiry affects display, not stored decisions. Reads use same visibility and deadline filters in all views, including details.
- Preserve portable Windows/localhost/SQLite constraints, source schema and safe UPD v2 migration/backup/confirmation. No modification of BZP 0.1.7 code, data, or version in this change. No direct internet or raw live database access from agents.

## Integration and handoff
1. Sales syncs (when connected), scans selected notices, checks source and deadline, records save/reject only on explicit/delegated authority.
2. Sales cross-checks CRM before creating a lead with notice objectId as external dedup key; CRM write uses separate CRM permissions, not this gateway. Read-only agents may produce feasibility, technical, risk, finance and legal recommendations referencing notice ID; send handoff to Sales with source URL, deadline, scope, decision requested.
3. Sales qualifies BANT and service fit; PM feasibility and offer approvals stay unchanged. No fabricated facts, price or commitments.
4. If backend absent, return unavailable; no mock result presented as live. Use mocked tests for development only.
5. Bridge must execute on authorized host, use secure authenticated local transport or approved private service, bind each execution to the authenticated orchestrator identity and tenant, and validate both read and write operation semantics. Other agents must not possess direct backend write credentials. The existing portable API at localhost is not directly reachable by cloud agents; an approved private bridge is required. Do not expose localhost to the public internet.

## Acceptance and deployment
Reference gateway uses dependency injection and standard Python; it enforces role/operation allowlist before dispatch. Trusted server must supply verified Principal and tenant-specific adapter; never construct principal from tool payload. Backend adapter, auth binding, secure bridge, persistent audit/idempotency and actual BZP source compatibility are deployment gates. Run local tests with `python3 -m unittest discover -s tests -p 'test_bzp_gateway.py' -v` from ai-project-team. Test actual adapter against a copy, then verify every role via authenticated calls, including direct route attempts and read-only no-mutation. Verify live BZP documentation before production. Until then BZP is defined and testable, not active in deployed runtime.
