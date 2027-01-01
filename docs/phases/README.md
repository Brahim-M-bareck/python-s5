# AXIOME — Phased implementation plan

**Authority:** `docs/Cahier-des-charges-jeu-2d.md` (CDC) → `docs/DECISIONS_APPROVED.md` → `AXIOME-docs/` → `design/` (visual only). Read `AGENTS.md` before claiming any task.

**Scope:** all 10 floors, fully playable, from floor-1 creation to the floor-10 ending. D13: floor 3 is an internal milestone followed by the full floor 4; no separate demo ending and no arrival stub.

## Overview

| Phase | Goal | Tasks | Status DONE / READY / WAITING / BLOCKED |
|---|---|---|---|
| **Phase R** | **Consolidate prototype floors 1–4 onto `docs/specs/FLOOR-CONTRACT.md` (added 2026-12-30)** | 8 | 8 / 0 / 0 / 0 (DONE on merge, with follow-ups R-07b and R-08b) |
| Phase 0 | Frozen shared foundation, approved contracts, specs, toolchain, types and mocks | 9 | 1 / 8 / 0 / 0 |
| Phase 1 | Core engine, DB, API/WS, worker, LLM/agents, perception, client shell (9 parallel tracks) | 9 | 0 / 0 / 9 / 0 |
| Phase 2 | Floor-3 internal milestone, HD-2D assets, social contracts, dialogue, objectives (P2-03 merged into R-04; 2 still blocked) | 9 | 0 / 1 / 5 / 2 |
| Phase 3 | All remaining 9 floors (1, 2, 4–10), D07 incitement, audio (10 parallel, not gated on D03 PENDING) | 11 | 0 / 0 / 4 / 0 + 7 PROTOTYPE (F01, F02, F04, F05, F06, F07, F08; F08 in working tree, not committed) |
| Phase 4 | Full 10-floor E2E, performance, reliability, privacy, deployment, balance, docs (7 unblocked + 1 blocked) | 8 | 0 / 0 / 7 / 1 |

**Parallel capacity:** after Phase 0, Phase 1 has **9 disjoint parallel tracks**, Phase 2 has **6 unblocked parallel tasks** (plus 2 blocked; P2-03 merged into R-04), Phase 3 has **10 parallel tracks** in the target plan (floor 7's approved local prototype no longer waits on D07), and Phase 4 has **7 unblocked parallel tasks** (plus 1 blocked). No phase requires fewer than 6 parallel contributors; no two parallel tasks edit the same file.

## Reality check (2026-12-30)

Floors 1–4 already exist as **working prototypes** on branch `integration/floors-3-4`
(floors 1–2: package style; floors 3–4: service style; 1 053 backend tests, 56 frontend tests
before Phase R; 1 140 backend and 64 frontend after it).
They were built before Phase 0 and do not yet follow the contracts. **Phase R** consolidates them
first; new floors 5–10 then follow `docs/specs/FLOOR-CONTRACT.md`. Phase 0/1 tasks stay valid as
the target platform but are re-scoped against existing code when claimed. Owner decisions of the
same day are in `docs/DECISIONS_APPROVED.md` §5.

## Status legend

- `PROTOTYPE` — playable code exists outside the contracts; finished through Phase R, not from scratch.
- `DONE` — written and accepted; no further work.
- `READY` — dependencies satisfied (or explicit mock available), can be claimed now.
- `WAITING` — planned and unblocked by PENDING decisions, but upstream tasks must merge first.
- `BLOCKED` — requires owner ratification of a `PENDING` definition in `docs/DECISIONS_APPROVED.md` §3; **do not start**.

## Task table

| ID | Title | Status | Dependencies | Owner |
|---|---|---|---|---|
| `R-01` | Floor contract, owner decisions and phase table | `DONE on merge` | — | Unclaimed |
| `R-02` | FloorGame protocol and registry-driven campaign | `DONE on merge` | `R-01` | Unclaimed |
| `R-03` | Floors 3–4 as packages behind FloorGame | `DONE on merge` | `R-02` | Unclaimed |
| `R-04` | Floor 3 conforms to ratified D03 | `DONE on merge` | `R-03` | Unclaimed |
| `R-05` | One relationship model for the campaign | `DONE on merge` | `R-03` | Unclaimed |
| `R-06` | Floors 3–4 in French source with EN/AR catalogues | `DONE on merge` | `R-03` | Unclaimed |
| `R-07` | One frontend shape for floors 1–4 | `DONE on merge` (incl. R-07b: panel strings in FR/EN/AR) | `R-06` | Unclaimed |
| `R-08` | Engineering hygiene: lint debt, CI, LLM replay | `DONE on merge` (incl. R-08b: LLM decision log) | `R-03` | Unclaimed |
| `P0-01` | Codify approved decisions and shared contributor rules | `DONE` | — | Integrator (planning pass) |
| `P0-02` | Align decision registry and plan document headers | `READY` | `P0-01` | Unclaimed |
| `P0-03` | Align JSON Schemas and example fixtures | `READY` | `P0-01` | Unclaimed |
| `P0-04` | Specify game creation, campaign lifecycle and restoration authority (C02 + C06) | `READY` | `P0-01` | Unclaimed |
| `P0-05` | Specify options vocabulary and event-by-event audience matrix (C03 + C04) | `READY` | `P0-01` | Unclaimed |
| `P0-06` | Specify dialogue publication pipeline and French template catalogue (C05 + D09) | `READY` | `P0-01` | Unclaimed |
| `P0-08` | Shared toolchain, coding standards and CI | `READY` | `P0-01` | Unclaimed |
| `P0-07` | Align content YAML and document validator | `READY` | `P0-02`, `P0-03`, `P0-04`, `P0-05`, `P0-06` | Unclaimed |
| `P0-09` | Shared generated types and deterministic mocks | `READY` | `P0-03`, `P0-04`, `P0-05`, `P0-06` | Unclaimed |
| `P1-01` | Pure domain model and deterministic turn engine | `WAITING` | `P0-07`, `P0-09` | Unclaimed |
| `P1-02` | Database schema, Alembic migrations and repositories | `WAITING` | `P0-04`, `P0-09` | Unclaimed |
| `P1-03` | FastAPI REST and WebSocket layer | `WAITING` | `P1-01`, `P1-02`, `P0-05` | Unclaimed |
| `P1-04` | Turn coordinator, job queue, lease/fence and recovery | `WAITING` | `P1-01`, `P1-02`, `P1-05` | Unclaimed |
| `P1-05` | LLM provider adapters, budget reservations and fallback driver | `WAITING` | `P0-09` | Unclaimed |
| `P1-06` | Agent observation, prompt construction and deterministic memory | `WAITING` | `P0-05`, `P0-09`, `P1-05` | Unclaimed |
| `P1-07` | Perception, audience projections and relationship deltas | `WAITING` | `P0-05`, `P0-09` | Unclaimed |
| `P1-08` | Phaser tilemap renderer, camera, A* preview and input | `WAITING` | `P0-08`, `P0-09` | Unclaimed |
| `P1-09` | React shell, HUD, dialogue box, inventory and history | `WAITING` | `P0-08`, `P0-09` | Unclaimed |
| `P2-01` | Shared tileset pipeline and floor-3 Tiled map | `WAITING` | `P0-09`, `P1-08` | Unclaimed |
| `P2-02` | HD-2D character sheets adapted to game-ready sprites | `WAITING` | `P0-01`, `P1-08` | Unclaimed |
| `P2-03` | Floor-3 secret_cooperation handler and failure/elimination branch | `PROTOTYPE` | `P0-07`, `P1-01` | Merged into `R-04` |
| `P2-04` | Floor-3 challenge UI panel and post-resolution reveal | `READY` | `P0-09` | Unclaimed |
| `P2-05` | Social contracts: alliances, initial commitments, betrayal and cancellation | `WAITING` | `P0-05`, `P1-01`, `P1-07` | Unclaimed |
| `P2-06` | Dialogue publication pipeline and French template catalogue | `WAITING` | `P0-06`, `P1-06`, `P1-07` | Unclaimed |
| `P2-07` | Objective evaluation framework and Victor/Emma handlers | `WAITING` | `P0-07`, `P1-01` | Unclaimed |
| `P2-08` | Lena and Adrian CDC objective handlers | `BLOCKED` | `P2-07`, `P3-10`, `RATIFY-D01-PENDING` | Unclaimed |
| `P2-09` | Floor-3 vertical-slice acceptance (internal milestone, no demo ending) | `BLOCKED` | `P2-01`, `P2-02`, `P2-03`, `P2-04`, `P2-05`, `P2-06`, `P2-07` | Unclaimed |
| `P3-F01` | Floor 1 — Le Réveil (fragment_collection) | `PROTOTYPE` | `P2-01`, `P2-02` | Unclaimed |
| `P3-F02` | Floor 2 — Les Secrets (document_verification) | `PROTOTYPE` | `P2-01`, `P2-02` | Unclaimed |
| `P3-F04` | Floor 4 — Le Marché (market_deposit) | `PROTOTYPE` | `P2-01`, `P2-02` | Unclaimed |
| `P3-F05` | Floor 5 — Le Labyrinthe (paired_console) | `PROTOTYPE` | `P2-01`, `P2-02` | Unclaimed |
| `P3-F06` | Floor 6 — La Pénurie (protection_allocation) | `PROTOTYPE` | `P2-01`, `P2-02` | Unclaimed |
| `P3-F07` | Floor 7 — Le Tribunal (evidence_trial) | `PROTOTYPE` | Floors 5–6 prototype; `P2-01`/`P2-02` deferred | OpenCode — feature/floors-7-8 |
| `P3-F08` | Floor 8 — La Vérité (station_reveal) | `PROTOTYPE` (implemented, not committed) | Floor 7 prototype; `P2-01`/`P2-02` deferred | OpenCode — feature/floors-7-8 |
| `P3-F09` | Floor 9 — Le Sacrifice (energy_contribution) | `WAITING` | `P2-01`, `P2-02` | Unclaimed |
| `P3-F10` | Floor 10 — Le Jugement (final_vote) | `WAITING` | `P2-01`, `P2-02` | Unclaimed |
| `P3-10` | D07 structured incitement and evidence chain | `WAITING` | `P2-05`, `P2-06` | Unclaimed |
| `P3-11` | Local SFX, ambient audio and mute control | `WAITING` | `P1-08`, `P2-02` | Unclaimed |
| `P4-01` | Full 10-floor traversal E2E and normal/rescue paths | `WAITING` | `P2-09`, `P3-F01`, `P3-F02`, `P3-F04`, `P3-F05`, `P3-F06`, `P3-F07`, `P3-F08`, `P3-F09`, `P3-F10` | Unclaimed |
| `P4-02` | Performance and load qualification | `WAITING` | `P4-01` | Unclaimed |
| `P4-03` | Reliability, recovery and restore rehearsal | `WAITING` | `P4-01`, `P0-04` | Unclaimed |
| `P4-04` | Confidentiality audit and audience-matrix conformance | `WAITING` | `P4-01`, `P2-06` | Unclaimed |
| `P4-05` | Production deployment, TLS reverse proxy and backups | `WAITING` | `P4-03` | Unclaimed |
| `P4-06` | Balance simulation and playtest | `WAITING` | `P4-01` | Unclaimed |
| `P4-07` | Final technical documentation and release notes | `WAITING` | `P4-02`, `P4-04`, `P4-05`, `P4-06` | Unclaimed |
| `P4-08` | Final objective predicates and ending-order conformance | `BLOCKED` | `P4-01`, `P2-08`, `RATIFY-D02-PENDING` | Unclaimed |

## Dependency graph

```mermaid
flowchart TD
  RATIFY_D01_PENDING(["Owner ratification: D01 PENDING §3"])
  RATIFY_D02_PENDING(["Owner ratification: D02/D03 PENDING §3"])
  subgraph P0["Phase 0"]
    P0_01["P0-01<br/>Codify approved decisions and shared contributor rules"]
    P0_02["P0-02<br/>Align decision registry and plan document headers"]
    P0_03["P0-03<br/>Align JSON Schemas and example fixtures"]
    P0_04["P0-04<br/>Specify game creation, campaign lifecycle and restoration authority (C02 + C06)"]
    P0_05["P0-05<br/>Specify options vocabulary and event-by-event audience matrix (C03 + C04)"]
    P0_06["P0-06<br/>Specify dialogue publication pipeline and French template catalogue (C05 + D09)"]
    P0_08["P0-08<br/>Shared toolchain, coding standards and CI"]
    P0_07["P0-07<br/>Align content YAML and document validator"]
    P0_09["P0-09<br/>Shared generated types and deterministic mocks"]
  end
  subgraph P1["Phase 1"]
    P1_01["P1-01<br/>Pure domain model and deterministic turn engine"]
    P1_02["P1-02<br/>Database schema, Alembic migrations and repositories"]
    P1_03["P1-03<br/>FastAPI REST and WebSocket layer"]
    P1_04["P1-04<br/>Turn coordinator, job queue, lease/fence and recovery"]
    P1_05["P1-05<br/>LLM provider adapters, budget reservations and fallback driver"]
    P1_06["P1-06<br/>Agent observation, prompt construction and deterministic memory"]
    P1_07["P1-07<br/>Perception, audience projections and relationship deltas"]
    P1_08["P1-08<br/>Phaser tilemap renderer, camera, A* preview and input"]
    P1_09["P1-09<br/>React shell, HUD, dialogue box, inventory and history"]
  end
  subgraph P2["Phase 2"]
    P2_01["P2-01<br/>Shared tileset pipeline and floor-3 Tiled map"]
    P2_02["P2-02<br/>HD-2D character sheets adapted to game-ready sprites"]
    P2_03["P2-03<br/>Floor-3 secret_cooperation handler and failure/elimination branch"]
    P2_04["P2-04<br/>Floor-3 challenge UI panel and post-resolution reveal"]
    P2_05["P2-05<br/>Social contracts: alliances, initial commitments, betrayal and cancellation"]
    P2_06["P2-06<br/>Dialogue publication pipeline and French template catalogue"]
    P2_07["P2-07<br/>Objective evaluation framework and Victor/Emma handlers"]
    P2_08["P2-08<br/>Lena and Adrian CDC objective handlers"]
    P2_09["P2-09<br/>Floor-3 vertical-slice acceptance (internal milestone, no demo ending)"]
  end
  subgraph P3["Phase 3"]
    P3_F01["P3-F01<br/>Floor 1 — Le Réveil (fragment_collection)"]
    P3_F02["P3-F02<br/>Floor 2 — Les Secrets (document_verification)"]
    P3_F04["P3-F04<br/>Floor 4 — Le Marché (market_deposit)"]
    P3_F05["P3-F05<br/>Floor 5 — Le Labyrinthe (paired_console)"]
    P3_F06["P3-F06<br/>Floor 6 — La Pénurie (protection_allocation)"]
    P3_F07["P3-F07<br/>Floor 7 — Le Tribunal (evidence_trial)"]
    P3_F08["P3-F08<br/>Floor 8 — La Vérité (station_reveal)"]
    P3_F09["P3-F09<br/>Floor 9 — Le Sacrifice (energy_contribution)"]
    P3_F10["P3-F10<br/>Floor 10 — Le Jugement (final_vote)"]
    P3_10["P3-10<br/>D07 structured incitement and evidence chain"]
    P3_11["P3-11<br/>Local SFX, ambient audio and mute control"]
  end
  subgraph P4["Phase 4"]
    P4_01["P4-01<br/>Full 10-floor traversal E2E and normal/rescue paths"]
    P4_02["P4-02<br/>Performance and load qualification"]
    P4_03["P4-03<br/>Reliability, recovery and restore rehearsal"]
    P4_04["P4-04<br/>Confidentiality audit and audience-matrix conformance"]
    P4_05["P4-05<br/>Production deployment, TLS reverse proxy and backups"]
    P4_06["P4-06<br/>Balance simulation and playtest"]
    P4_07["P4-07<br/>Final technical documentation and release notes"]
    P4_08["P4-08<br/>Final objective predicates and ending-order conformance"]
  end
  P0_01 --> P0_02
  P0_01 --> P0_03
  P0_01 --> P0_04
  P0_01 --> P0_05
  P0_01 --> P0_06
  P0_01 --> P0_08
  P0_02 --> P0_07
  P0_03 --> P0_07
  P0_04 --> P0_07
  P0_05 --> P0_07
  P0_06 --> P0_07
  P0_03 --> P0_09
  P0_04 --> P0_09
  P0_05 --> P0_09
  P0_06 --> P0_09
  P0_07 --> P1_01
  P0_09 --> P1_01
  P0_04 --> P1_02
  P0_09 --> P1_02
  P1_01 --> P1_03
  P1_02 --> P1_03
  P0_05 --> P1_03
  P1_01 --> P1_04
  P1_02 --> P1_04
  P1_05 --> P1_04
  P0_09 --> P1_05
  P0_05 --> P1_06
  P0_09 --> P1_06
  P1_05 --> P1_06
  P0_05 --> P1_07
  P0_09 --> P1_07
  P0_08 --> P1_08
  P0_09 --> P1_08
  P0_08 --> P1_09
  P0_09 --> P1_09
  P0_09 --> P2_01
  P1_08 --> P2_01
  P0_01 --> P2_02
  P1_08 --> P2_02
  P0_07 --> P2_03
  P1_01 --> P2_03
  P0_09 --> P2_04
  P0_05 --> P2_05
  P1_01 --> P2_05
  P1_07 --> P2_05
  P0_06 --> P2_06
  P1_06 --> P2_06
  P1_07 --> P2_06
  P0_07 --> P2_07
  P1_01 --> P2_07
  P2_07 --> P2_08
  P3_10 --> P2_08
  RATIFY_D01_PENDING --> P2_08
  P2_01 --> P2_09
  P2_02 --> P2_09
  P2_03 --> P2_09
  P2_04 --> P2_09
  P2_05 --> P2_09
  P2_06 --> P2_09
  P2_07 --> P2_09
  P2_01 --> P3_F01
  P2_02 --> P3_F01
  P2_01 --> P3_F02
  P2_02 --> P3_F02
  P2_01 --> P3_F04
  P2_02 --> P3_F04
  P2_01 --> P3_F05
  P2_02 --> P3_F05
  P2_01 --> P3_F06
  P2_02 --> P3_F06
  P2_01 --> P3_F07
  P2_02 --> P3_F07
   P3_F07 --> P3_F08
   P2_01 -. target platform, deferred for prototype .-> P3_F08
   P2_02 -. target platform, deferred for prototype .-> P3_F08
  P2_01 --> P3_F09
  P2_02 --> P3_F09
  P2_01 --> P3_F10
  P2_02 --> P3_F10
  P2_05 --> P3_10
  P2_06 --> P3_10
  P1_08 --> P3_11
  P2_02 --> P3_11
  P2_09 --> P4_01
  P3_F01 --> P4_01
  P3_F02 --> P4_01
  P3_F04 --> P4_01
  P3_F05 --> P4_01
  P3_F06 --> P4_01
  P3_F07 --> P4_01
  P3_F08 --> P4_01
  P3_F09 --> P4_01
  P3_F10 --> P4_01
  P4_01 --> P4_02
  P4_01 --> P4_03
  P0_04 --> P4_03
  P4_01 --> P4_04
  P2_06 --> P4_04
  P4_03 --> P4_05
  P4_01 --> P4_06
  P4_02 --> P4_07
  P4_04 --> P4_07
  P4_05 --> P4_07
  P4_06 --> P4_07
  P4_01 --> P4_08
  P2_08 --> P4_08
  RATIFY_D02_PENDING --> P4_08
```

Pseudo-node `RATIFY-D01-PENDING` / `RATIFY-D02-PENDING` denotes owner ratification recorded in `docs/DECISIONS_APPROVED.md` §3, not a code task.

## Conflict-prone file ownership (single writer)

| File / glob | Sole owner |
|---|---|
| `AGENTS.md`, `CLAUDE.md`, `docs/DECISIONS_APPROVED.md`, `docs/phases/README.md` | P0-01 |
| `AXIOME-docs/decisions.json`, plan doc headers, `AXIOME-docs/docs/API.md` | P0-02 |
| `AXIOME-docs/contracts/**` (schemas + examples) | P0-03 |
| `docs/specs/GAME-CREATION.md`, `docs/specs/RESTORATION.md` | P0-04 |
| `docs/specs/OPTIONS-CONTRACT.md`, `docs/specs/AUDIENCE-MATRIX.md` | P0-05 |
| `docs/specs/DIALOGUE-PUBLICATION.md`, `docs/specs/DIALOGUE-TEMPLATES.md` | P0-06 |
| `AXIOME-docs/content/**/*.yaml`, `AXIOME-docs/validate_docs.py`, `AXIOME-docs/docs/ANNEXES.md` | P0-07 |
| `compose.yaml`, `.env.example`, `backend/pyproject.toml`, `backend/requirements.lock`, `frontend/package.json`, `frontend/package-lock.json`, `frontend/tsconfig.json`, `frontend/eslint.config.js`, `.github/workflows/ci.yml`, `docs/CODING_STANDARDS.md` | P0-08 |
| `backend/src/axiome/shared/contracts/**`, `frontend/src/shared/contracts/**`, `frontend/src/shared/api/**`, `backend/tests/mocks/**`, `backend/tests/conftest.py`, `frontend/tests/mocks/**` | P0-09 |
| Floor YAML files (`floor_NN.yaml`) after alignment | P3-F01..P3-F10 (one per floor) |
| `compose.prod.yaml`, `Dockerfile`s, `.env.production.example` | P4-05 |

Phase 0 contracts, schemas, specs, toolchain, and mocks are frozen once `P0-07` / `P0-08` / `P0-09` merge. Later tasks consume them; contract changes go through the integrator as a new Phase 0-revision task, never by editing another task's files.

## How to claim a task

1. Read `AGENTS.md`, `docs/DECISIONS_APPROVED.md`, `docs/phases/README.md`, and your `docs/phases/phase-N/TASK-ID.md`.
2. Check status is `READY`, all dependencies are `DONE` (except explicitly declared mocks), and the task is unclaimed.
3. Announce `TASK-ID` + your name in the coordination channel/issue before starting. One contributor, one branch, one PR per task.
4. Touch **only** the files in your task's **Allowed files**. If you need another file, stop and escalate to the integrator.
5. In the PR, attach the acceptance-criteria checklist and test output; the integrator updates this README status table on merge (contributors do not edit `docs/phases/README.md`).
6. `BLOCKED` tasks become claimable only after the owner ratifies the relevant PENDING proposal in `docs/DECISIONS_APPROVED.md` §3 and updates `decisions.json`.

## Coverage verification

### CDC sections

| CDC section | Covered by |
|---|---|
| §1.1–1.3 context & objectives | P0-01, P1-01, P1-09, P4-01 |
| §2.1–2.3 player & autonomous agents, 4 characters | P0-07, P1-05, P1-06, P2-02, P2-07, P2-08 |
| §3.1–3.3 world, 10 floors, movement & interactions | P1-01, P1-08, P2-01, P3-F01..P3-F10 |
| §3.4 alliances, negotiations, betrayals | P2-05, P2-06, P3-10 |
| §3.5 floor-3 dilemma & elimination | P2-03 (BLOCKED on D03 PENDING), P2-04, P2-09 (BLOCKED) |
| §3.6 objectives, early ending, victory/defeat | P0-02, P2-07, P2-08 (BLOCKED), P4-08 (BLOCKED) |
| §4.1–4.5 French dialogue, confidential information, reporting | P1-06, P1-07, P2-06, P4-04, P4-07 |
| §5.1–5.5 persistence, saves, recovery, reliability | P1-02, P1-04, P4-03, P4-05 |
| §6.1–6.6 AI performance, latency, budget | P1-05, P1-04, P4-02, P4-06 |
| §7–9 technical, security, validation | P0-08, P0-09, P4-02, P4-04, P4-06, P4-07 |

### Decisions, reviews and test plans

| Item | Covered by |
|---|---|
| D01, D02 | P0-01, P0-02, P0-07, P2-07, P2-08 (BLOCKED), P4-08 (BLOCKED) |
| D03 | P0-01, P0-07, P2-03 (BLOCKED), P2-04, P2-09 (BLOCKED) |
| D04, D05, D06 | P0-03, P0-05, P2-05, P3-10 |
| D07 | P0-03, P3-10 (post-floor-3, required in final product), P2-08, P3-F07 |
| D08, D09 | P0-06, P1-03, P1-06, P1-07, P2-06, P4-04 |
| D10, D11 | P1-01, P1-08, P1-09, P4-06 |
| D12, D13 | P0-02, P0-07, P2-09, P3-F01..P3-F10, P4-01 |
| D14, D15 | P1-04, P4-02, P4-03, P4-05 |
| D16, D17 | P0-05, P1-07, P4-02, P4-04, P4-06 |
| C02–C06 | P0-04 (C02/C06), P0-05 (C03/C04), P0-06 (C05), P0-03/P0-07/P0-09 (contracts) |
| C01, C07–C14 | P0-01, P0-02, P0-03, P0-07, P0-08, P1-03, P1-04, P2-09, P4-03, P4-04 |
| M01–M12 | P2-09 (M12 rewritten without D13 arrival stub), P4-01, P4-02, P4-03 |
| U01–U12, A01–A06, I01–I12, E01–E04, F01–F10 | P1-01 (U01–U05,U10,U12), P1-02/03/04 (I01–I12), P1-05/06 (A01–A06), P1-07 (U07,U08), P2-07/08 (U09,U11), P2-03 (F03), P3-F01..P3-F10 (F01,F02,F04–F10), P2-09/P4-01 (E01–E04), P4-02/03/04/06 (measurable criteria) |

### Ten floors (all required in the final product)

| Floor | Canonical YAML / handler | Map task | Handler & UI task | Test case |
|---|---|---|---|---|
| 1 — Le Réveil | `AXIOME-docs/content/floors/floor_01.yaml` / `fragment_collection` | P3-F01 | P3-F01 | F01 |
| 2 — Les Secrets | `floor_02.yaml` / `document_verification` | P3-F02 | P3-F02 | F02 |
| 3 — Le Dilemme | `floor_03.yaml` / `secret_cooperation` (D03 A) | P2-01 | P2-03 (BLOCKED on D03 PENDING), P2-04 | F03 |
| 4 — Le Marché | `floor_04.yaml` / `market_deposit` | P3-F04 | P3-F04 | F04 |
| 5 — Le Labyrinthe | `floor_05.yaml` / `paired_console` | P3-F05 | P3-F05 | F05 |
| 6 — La Pénurie | `floor_06.yaml` / `protection_allocation` | P3-F06 | P3-F06 | F06 |
| 7 — Le Tribunal | `floor_07.yaml` / `evidence_trial` | P3-F07 | P3-F07 (local `f05.lies` evidence; D07 integration later) | F07 |
| 8 — La Vérité | `floor_08.yaml` / `station_reveal` | P3-F08 | P3-F08 | F08 |
| 9 — Le Sacrifice | `floor_09.yaml` / `energy_contribution` | P3-F09 | P3-F09 | F09 |
| 10 — Le Jugement | `floor_10.yaml` / `final_vote` | P3-F10 | P3-F10 | F10 |

### All 54 design screens

All screens are `A_VERIFIER` in `design/README.md` (54 previews absent). `COVERED` = used as visual reference for an implemented rule/screen; `DEFERRED` = listed in `docs/DECISIONS_APPROVED.md` §2.6 (no rule implemented); `PARTIAL` = only the approved subset implemented.

| Screen path | Treatment / note | Owning task | Status |
|---|---|---|---|
| `design/01_etages/etage_01_le_reveil/map` | Map (visual reference → real Tiled map) | P3-F01 | COVERED |
| `design/01_etages/etage_01_le_reveil/challenges/coffres_personnels` | extra coffer rule not in YAML | P3-F01 | DEFERRED |
| `design/01_etages/etage_01_le_reveil/challenges/porte_double_verrou` | double-lock rule not in YAML | P3-F01 | DEFERRED |
| `design/01_etages/etage_02_les_secrets/map` | Map (visual reference → real Tiled map) | P3-F02 | COVERED |
| `design/01_etages/etage_02_les_secrets/challenges/broyeuse` | shredder rule not in YAML | P3-F02 | DEFERRED |
| `design/01_etages/etage_02_les_secrets/challenges/bureau_archiviste` | archivist rule not in YAML | P3-F02 | DEFERRED |
| `design/01_etages/etage_03_le_dilemme/map` | Map (visual reference → real Tiled map) | P2-01 | COVERED |
| `design/01_etages/etage_03_le_dilemme/challenges/tableau_consequences` | 35/62/88 % probabilities and chalk erasure deferred; visual mood only | P2-04 | DEFERRED |
| `design/01_etages/etage_03_le_dilemme/challenges/pupitre_veto` | veto token deferred | P2-04 | DEFERRED |
| `design/01_etages/etage_04_le_marche/map` | Map (visual reference → real Tiled map) | P3-F04 | COVERED |
| `design/01_etages/etage_04_le_marche/challenges/marche_noir` | black-market rule not in YAML | P3-F04 | DEFERRED |
| `design/01_etages/etage_04_le_marche/challenges/banque_dettes` | 3 CR loan +1 interest deferred | P3-F04 | DEFERRED |
| `design/01_etages/etage_05_le_labyrinthe/map` | Map (visual reference → real Tiled map) | P3-F05 | COVERED |
| `design/01_etages/etage_05_le_labyrinthe/challenges/salle_miroirs` | paired_console room visual (1-turn activation window) | P3-F05 | COVERED |
| `design/01_etages/etage_05_le_labyrinthe/challenges/brouilleur` | radio-jamming action deferred | P3-F05 | DEFERRED |
| `design/01_etages/etage_06_la_penurie/map` | Map (visual reference → real Tiled map) | P3-F06 | COVERED |
| `design/01_etages/etage_06_la_penurie/challenges/reserve_cachee` | secret seal beyond protection_allocation deferred | P3-F06 | DEFERRED |
| `design/01_etages/etage_06_la_penurie/challenges/tableau_donateurs` | shared-ration mechanic deferred | P3-F06 | DEFERRED |
| `design/01_etages/etage_07_le_tribunal/map` | Map (visual reference → real Tiled map) | P3-F07 | COVERED |
| `design/01_etages/etage_07_le_tribunal/challenges/banc_temoin` | witness-calling / objection hammer deferred | P3-F07 | DEFERRED |
| `design/01_etages/etage_07_le_tribunal/challenges/salle_deliberations` | evidence_trial majority-vote room visual | P3-F07 | COVERED |
| `design/01_etages/etage_08_la_verite/map` | Map (visual reference → real Tiled map) | P3-F08 | COVERED |
| `design/01_etages/etage_08_la_verite/challenges/registre_cameras` | station_reveal camera station visual | P3-F08 | COVERED |
| `design/01_etages/etage_08_la_verite/challenges/serveur_supprime` | deleted-server image-reveal deferred | P3-F08 | DEFERRED |
| `design/01_etages/etage_09_le_sacrifice/map` | Map (visual reference → real Tiled map) | P3-F09 | COVERED |
| `design/01_etages/etage_09_le_sacrifice/challenges/tableau_testaments` | mandatory sacrifice conflicts with NARRATIVE §09 | P3-F09 | DEFERRED |
| `design/01_etages/etage_09_le_sacrifice/challenges/salle_refroidissement` | energy_contribution room visual | P3-F09 | COVERED |
| `design/01_etages/etage_10_le_jugement/map` | Map (visual reference → real Tiled map) | P3-F10 | COVERED |
| `design/01_etages/etage_10_le_jugement/challenges/siege_axiome` | final_vote plurality vote visual | P3-F10 | COVERED |
| `design/01_etages/etage_10_le_jugement/challenges/miroir_memoire` | 84 % persuasion / decree labels deferred | P3-F10 | DEFERRED |
| `design/02_bilan/bilan_epreuve` | Qualitative impressions + outcome report; exact gauges & share-card export DEFERRED | P1-09 + P4-01 | PARTIAL |
| `design/03_personnages/planche_personnages` | Cast sheet visual reference | P2-02 | COVERED |
| `design/03_personnages/fiche_personnages` | Canonical newer HD-2D sheet (identity source) | P2-02 | COVERED |
| `design/03_personnages/fiche_personnages/_anciennes_versions/20261221_2059` | Archival sprite sheet | — | DEFERRED |
| `design/03_personnages/integration_moteur` | 32 px tiles, 48×48 sprites, anchor (24,46), 20×12 box, HUD/outline impressions; reserve spawn 05/06 dropped | P1-08 + P1-09 + P2-02 | COVERED (with recorded incompatibilities) |
| `design/03_personnages/marche/victor` | marche visual reference for victor | P2-02 | COVERED |
| `design/03_personnages/actions/victor` | actions visual reference for victor | P2-02 | COVERED |
| `design/03_personnages/portraits/victor` | portraits visual reference for victor | P1-09 | COVERED |
| `design/03_personnages/reactions/victor` | reactions visual reference for victor | P2-02 | COVERED |
| `design/03_personnages/marche/lena` | marche visual reference for lena | P2-02 | COVERED |
| `design/03_personnages/actions/lena` | actions visual reference for lena | P2-02 | COVERED |
| `design/03_personnages/portraits/lena` | portraits visual reference for lena | P1-09 | COVERED |
| `design/03_personnages/reactions/lena` | reactions visual reference for lena | P2-02 | COVERED |
| `design/03_personnages/marche/adrian` | marche visual reference for adrian | P2-02 | COVERED |
| `design/03_personnages/actions/adrian` | actions visual reference for adrian | P2-02 | COVERED |
| `design/03_personnages/portraits/adrian` | portraits visual reference for adrian | P1-09 | COVERED |
| `design/03_personnages/reactions/adrian` | reactions visual reference for adrian | P2-02 | COVERED |
| `design/03_personnages/marche/emma` | marche visual reference for emma | P2-02 | COVERED |
| `design/03_personnages/actions/emma` | actions visual reference for emma | P2-02 | COVERED |
| `design/03_personnages/portraits/emma` | portraits visual reference for emma | P1-09 | COVERED |
| `design/03_personnages/reactions/emma` | reactions visual reference for emma | P2-02 | COVERED |
| `design/01_etages/etage_03_le_dilemme/map/_anciennes_versions/20261221_2101` | Archival floor-3 map variant | — | DEFERRED |
| `design/_non_classe/classic_rpg_dialogue_interface` | English Astrolabe Lock prototype, no AXIOME screen match | — | DEFERRED |
| `design/_non_classe/main_game_screen_floor_03` | English Astrolabe Lock prototype, no AXIOME screen match | — | DEFERRED |

### Verification performed on this plan

- **Circular dependencies:** 0 (full DFS over all 46 tasks).
- **Overlapping allowed files between parallel tasks:** 0 (dependency-aware glob overlap check across all 46 tasks).
- **Unknown dependency IDs:** 0 (the two `RATIFY-*` pseudo-dependencies are explicit owner-ratification gates).
- **Design screens enumerated:** 54 / 54 (50 canonical classified + 2 archival versions + 2 unclassified English prototypes).
- **Floors covered:** 10 / 10; **C02–C06 promoted to Phase 0:** 5 / 5.
- **Blocked tasks:** 4 (`P2-03`, `P2-08`, `P2-09`, `P4-08`) — all trace to `docs/DECISIONS_APPROVED.md` §3 PENDING proposals; everything else is planned with contracts and mocks.
