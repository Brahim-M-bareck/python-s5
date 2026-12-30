# AXIOME — Shared contributor rules

This file is the single source of shared working rules for every human and AI contributor, regardless of tool or language. `CLAUDE.md` imports it via `@AGENTS.md`. Task-specific rules live in `docs/phases/phase-N/TASK-ID.md`; the shape every floor must follow lives in `docs/specs/FLOOR-CONTRACT.md`; normative game rules live in `docs/Cahier-des-charges-jeu-2d.md` and `docs/DECISIONS_APPROVED.md`.

## 1. Authority order

1. `docs/Cahier-des-charges-jeu-2d.md` (CDC) — highest normative authority.
2. `docs/DECISIONS_APPROVED.md` — approved decisions D01–D17, derived rules, numeric override rule, deferred mechanics list, and PENDING proposals.
3. `AXIOME-docs/` (revision 1.1 candidate plan, schemas, content YAML, tests plan) — authoritative wherever not superseded by 1–2. On numeric conflicts between the plan and `design/`, **the plan wins**.
4. `design/` — visual and UX reference only (54 screens, all `A_VERIFIER`; 50 canonical classified screens, 2 archival, 2 unclassified English prototypes excluded). No design screen creates a game rule.

**The final product contains all 10 floors, fully playable.** Floor 3 is an internal milestone with a normal transition to full floor 4 (D13). There is no separate demo ending or arrival stub.

## 2. Non-negotiable architecture and product invariants

- Python/FastAPI backend, React + Phaser frontend, PostgreSQL, Docker; REST + WebSocket. Monolithic modular layout matching the existing `backend/src/axiome/features/*` and `frontend/src/features/*` folders.
- **The engine arbitrates all rules.** Frontend never decides outcomes; it renders projections and sends intents.
- **The LLM never arbitrates rules.** It proposes structured `TurnPlan` / agent decisions through `llm` adapters and is bounded by budgets, fences, and deterministic validation.
- Pure engine/domain code imports neither FastAPI, nor ORM, nor any LLM SDK.
- Deterministic given the same accepted command, canonical state, and configured seed/provider mode. No per-movement LLM call.
- **Confidentiality (D08/D09/D17):** secrets, `world_facts`, agent memories, private objectives, LLM prompts/responses, and private messages never enter frontend payloads, logs, caches, or public assets. Public events are filtered by the normative event-by-event audience matrix (`docs/specs/AUDIENCE-MATRIX.md`). Audiences are frozen at publication; later visibility changes never retroactively disclose private events.
- **No exact trust percentages** or 12-pair internal relationship matrix in any UI, export, or log. Only derived qualitative impressions (`ALLY`, `NEUTRAL`, `WARY`, `HOSTILE`) cross the public projection.
- In-game text in French (source and default), English and Arabic (D09 amended 2026-12-30): engine code writes French source text only, through deterministic templates for negotiation, refusal, bluff, and informal speech; EN/AR come from translation catalogues. Human free text is escaped on render and never creates obligations.
- Server-authorized tile grid: 32×32 px orthogonal tiles; sprites 48×48 px with anchor (24, 46); 20×12 px collision box is presentation-only; authoritative movement is cardinal A\\* on tile centers with stable rotating tie-break and no dynamic character collisions (D10 A). Spawn slots 0–3 only. Character identity follows the newer HD-2D sheets; see `docs/DECISIONS_APPROVED.md` §2.5 for the recorded incompatibilities.
- No remote CDN scripts, remote fonts, or unlicensed third-party assets in the game client. All assets are served locally from `assets/public/`.
- No `TALK`, proposal, trade, or dialogue action may be executed while a character is `ELIMINATED`, and no action other than `WAIT`/recovery on an `ERROR` character. No turn/action/movement is allowed once `game.status == FINISHED`.

## 3. One task = one pull request = disjoint file ownership

- Work only on the files listed under **Allowed files** in your task document. Never edit a file owned by another task in the same phase, and never edit a shared conflict-prone file unless it is explicitly in your allowed list.
- Shared conflict-prone files are centrally owned: `AGENTS.md`, `CLAUDE.md`, `docs/DECISIONS_APPROVED.md`, `docs/phases/README.md` → `P0-01`; `AXIOME-docs/decisions.json`, schemas, `validate_docs.py`, content YAML, `compose.yaml`, package manifests/lockfiles, CI → their single Phase 0 owner (see `docs/phases/README.md`). Later tasks consume these as frozen contracts.
- Every task declares **Contracts** (upstream inputs + downstream outputs) and **Temporary mocks** for dependencies that are not yet implemented. Build against the contract/mock; never stub or weaken a downstream contract to make your own task pass.
- If you discover a contract gap, an undocumented dependency, or a file conflict: **stop, do not improvise a rule**, and report it to the integrator for a contract revision. Do not resolve ambiguity by choosing a PENDING proposal.
- `BLOCKED` tasks must not be started, partially implemented with guessed semantics, or unblocked by an individual contributor. Only the owner of `docs/DECISIONS_APPROVED.md` may ratify PENDING definitions and flip a task's status.

## 4. Verification and quality gates

- Every implementation task must include tests from `AXIOME-docs/docs/TEST-PLAN.md` (U/A/I/E/F families), update its task status only in its own PR, and pass the applicable CI checks (`ruff`/`mypy`/`pytest` backend; `tsc`/`eslint`/`vitest` frontend; `validate_docs.py` for documentation contracts).
- Determinism, confidentiality, and audience-filter assertions are mandatory in any task touching engine state, events, or projections.
- Public event types and endpoints must follow `AXIOME-docs/docs/API.md`; state fields must follow `AXIOME-docs/contracts/*.schema.json`.
- No dependency installs or lockfile changes except in `P0-08`. No framework config edits except in `P0-08` (and `P4-05` for production deployment files).

## 5. How to claim a task

1. Read `docs/phases/README.md` (task table + Mermaid graph), this file, `docs/DECISIONS_APPROVED.md`, and your `docs/phases/phase-N/TASK-ID.md`.
2. Confirm the task status is `READY` (not `WAITING`, `BLOCKED`, or `DONE`), all its dependencies are `DONE`, and no other contributor has claimed it.
3. Announce the claim in the coordination channel / issue with your task ID before writing code. One contributor per task; one branch/PR per task.
4. In your PR description, repeat the task ID, list the allowed files touched, and attach the acceptance-criteria checklist.
5. Do not merge before its declared dependencies are merged, and do not edit `docs/phases/README.md` status yourself except through the integrator's merge checklist.
