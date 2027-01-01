# AXIOME — Floor contract (one shape for all ten floors)

**Status:** DRAFT v0.1 — direction approved by the project owner on 2026-12-30.
**Owner:** integrator (Phase R, task `R-01`).
**Applies to:** every floor package, existing (1–4) and new (5–10).
**Authority:** subordinate to the CDC and `docs/DECISIONS_APPROVED.md`. This file defines *shape*
(interfaces, layout, data that crosses floor boundaries), never game rules.

---

## 1. Why this document exists

Floors 1–4 were built in parallel by different people and ended up in two styles (state before
Phase R; section 9 tracks what has been migrated since):

| Aspect | Floors 1–2 (`floor_01/`, `floor_02/`) | Floors 3–4 (`floor_03.py`, `floor_04.py`, `service.py`) |
|---|---|---|
| Layout | one package per floor, small modules | two rule files + one 1 000-line service |
| Turn API | `start / options / play(action_id) / finished` | `play_floor3_turn / play_floor4_turn / talk` on a service |
| Events | `common.events.Event` dataclass | plain `dict` with `audience` key |
| Relations | symmetric trust −3…+3 per pair | directional `trust/affinity/suspicion/hostility` 0–100 (D11) |
| Persistence | seed + action log, replayed (`GameStore`) | full JSON snapshot (`SessionRepository`), Postgres/SQLite |
| Languages | FR source + EN/AR catalogues | Arabic strings hard-coded |
| Frontend | `floor_0N/FloorN.tsx` + Phaser room scene | `App.tsx` + `Floor3Panel` / `Floor4Panel` + `MapScene` |
| Glue | `session/campaign.py` | `session/floors34_adapter.py` (temporary trust mapping) |

Six more floors must not add a third or fourth style. Every floor from now on follows the contract
below, and floors 3–4 are migrated onto it (section 9).

---

## 2. Folder layout of a floor

```text
backend/src/axiome/features/challenges_floors/
  common/                 # shared by every floor; no floor-specific rule here
    floor.py              # FloorGame protocol (FloorOutcome / CampaignCarry: target types, §4)
    events.py  options.py  bonds.py  characters.py  text.py  translate.py
    social/               # D11 relations, memories, commitments, agents, movement (floors 3+)
  floor_NN/
    __init__.py           # exports the game class only: `from .engine import FloorNNGame`
    config.py             # frozen dataclass of every tunable number (D11/D12 values)
    state.py              # dataclasses, no rules; `new_state(...)`
    actions.py            # action identifiers (string constants)
    <rule modules>.py     # one module per challenge / phase, pure functions over state
    agents.py             # deterministic agent policy (LLM proposals go through llm/ adapters)
    narrative.py          # French source text (D09 templates); no rule decisions
    projection.py         # `player_view(game)` — the ONLY function that builds client data
    engine.py             # FloorNNGame: implements the protocol, sequences the phases
  translations/floor_NN.py  # FR source -> (EN, AR)
  session/                # campaign + registry + persistence + HTTP + LLM adapter;
                          # knows no floor rule (floors.py is the only file that knows two floors)

backend/tests/unit/challenges/floor_NN/
  test_rules.py  test_projection_privacy.py  test_determinism.py  test_solvability.py

frontend/src/features/challenges_floors/
  floor_NN/
    FloorNN.tsx           # screen root, receives the projected view
    scene.ts  map.ts      # Phaser room scene and tile map
    Hud.tsx  SummaryScreen.tsx  describe.ts  types.ts
  translations/floor_NN.ts
frontend/tests/challenges/floor_NN/
```

Rules:

- A floor package imports only `common/` and its own modules. **Never another floor package.**
  What a floor needs from the previous one arrives through `CampaignCarry` (section 4).
- No module in `floor_NN/` imports FastAPI, an ORM, an LLM SDK, `os.environ` or the filesystem.
- One file, one responsibility; a module above ~400 lines is a signal to split.
- Turn orchestration that needs an LLM receives it as an injected `decide` function
  (see `floor_03/turn.py`); the floor never imports the adapter.
- **Transitional:** floors 3–4 keep their state in the shared social `Session`
  (`session/social_service.py`); their `FloorGame` objects are `Floor3Game` / `Floor4Game` in
  `session/social_floors.py`. New floors use the floor 1–2 shape: a pure `floor_NN/engine.py`.
- A floor builds its own exit contract in `floor_NN/handoff.py` (see `floor_02/handoff.py`,
  `floor_04/handoff.py`). Relations cross a floor boundary only as D11 `Relations`.

---

## 3. The `FloorGame` protocol (backend)

```python
class FloorGame(Protocol):
    number: ClassVar[int]                    # 1..10

    @property
    def finished(self) -> bool: ...          # True once nothing is left to play
    @property
    def version(self) -> int: ...            # increases by exactly 1 per accepted action

    def start(self) -> list[Event]: ...      # opening scene; must not change rules state
    def play(self, action: Action) -> list[Event]: ...   # raises IllegalAction, never partial
    def view(self) -> dict[str, Any]: ...    # player projection (audience-filtered)
    def outcome(self) -> FloorOutcome: ...   # TARGET, not yet in code (see note below)
```

- `Action` is either an option id (`str`) offered by the view, or a structured intent
  (`dict` with a `kind` key) validated by the floor. Unknown keys are rejected.
- `play` decides everything: the browser sends intents, the engine arbitrates (AGENTS §2).
- Agents choose **before** the player's action is applied (simultaneous resolution).
- `view()` contains `floor`, `version`, `player`, and only data the player may see
  (D08/D11/D17): no seeds, solutions, memories, private objectives, raw relation numbers.
- A floor never constructs the next floor. `session/campaign.py` does, through a registry:

```python
FLOORS: dict[int, Callable[[str, int, CampaignCarry], FloorGame]] = {1: ..., 2: ..., ...}
```

> **Current code (after Phase R).** `outcome()`, `FloorOutcome` and `CampaignCarry` are the target
> shape and do not exist yet. Today `session/floors.py` holds `REGISTRY: dict[type, FloorEntry]`
> with `FloorEntry(view, can_leave, enter_next, accepts_intents, auto_advance)`; `enter_next`
> builds the next floor from the finished one, using the handoff function the finished floor
> exports (e.g. `floor_02/handoff.py::carry_to_floor_three`). Floor 5 follows the same pattern
> (§10) until `CampaignCarry` is introduced.

The campaign holds no `isinstance` chains and no floor-specific branches. A registry entry with
`auto_advance=True` enters the next floor as soon as the current one finishes (3 → 4, D13).

---

## 4. `CampaignCarry` — the only data that crosses floors

```python
@dataclass(frozen=True)
class CampaignCarry:
    player: str
    seed: int
    version: int                             # next floor continues the version stream
    survivors: tuple[str, ...]               # stable role order
    eliminated: tuple[str, ...]
    credits: Mapping[str, int]               # CR (floors 1–2 call them "points")
    integrity: Mapping[str, int]             # INT 0–100 (D11)
    relations: Mapping[tuple[str, str], Relation]  # directional, (from, to)
    memories: Mapping[str, AgentMemory]      # server-only
    flags: Mapping[str, Any]                 # named facts later floors read (lies, fates, …)
```

- **One relationship scale for the whole campaign:** directional metrics per D11
  (`trust`, `affinity`, `suspicion`, `hostility`, 0–100, start 50/50/0/0). Only the
  qualitative impression (§2.2 of DECISIONS_APPROVED) crosses to the client.
  Floors 1–2 still use a symmetric −3…+3 score internally; since `R-05` the single legal
  conversion is `floor_02/handoff.py` (`LEVEL_TO_RELATION`). Migrating their internals to D11
  was owner proposal P-R05, declined by the owner on 2027-01-01 (internal scale kept).
- `flags` keys are namespaced `fNN.<name>` (e.g. `f02.fates`, `f01.lies`) and documented in the
  producing floor's `state.py`. A later floor that reads a flag lists it in its task file.
- Eliminated characters stay eliminated; commitments made impossible by the floor change are
  `CANCELLED` without penalty (D05).

---

## 5. Events

- One type: `common.events.Event(type, actor, target, text, data, audience)`.
- `audience` is computed when the event is created and **frozen** (D17). `None` means public.
- The campaign filters events for the player before they leave the server; the router never
  re-derives audiences.
- Event `type` names are `snake_case` and listed in the floor's `narrative.py` or `projection.py`
  docstring; public ones must exist in `docs/specs/AUDIENCE-MATRIX.md` once `P0-05` lands.
- **Recorded exception (floors 3–4):** they still emit plain `dict` events with `UPPER_CASE`
  types and a list `audience`. The same rule applies: a missing or `None` audience is public,
  an empty list is visible to nobody. New floors (5+) use `Event`.

---

## 6. Determinism and saving

- A game is `player + seed + ordered list of accepted actions`. Replaying them rebuilds the exact
  state (`session/service.py::_replay`). No floor stores wall-clock time or global randomness;
  every random draw uses the state's seeded `Random`.
- LLM proposals are allowed only through an adapter and validated by the engine. Each raw
  proposal is saved next to the action that produced it (`SavedGame.decisions[str(version)]`,
  `session/decision_log.py`, R-08b); replay feeds it back and never calls the model, so
  `seed + actions + decisions` rebuilds the same state. The server asks an LLM only on explicit
  opt-in (`AXIOME_CAMPAIGN_LLM=1` plus the `LLM_*` settings); otherwise agents are deterministic.
  The record never reaches a view, an event or a log.
- Storage is behind `GameStore`; PostgreSQL arrives with `P1-02` as another implementation.

---

## 7. Languages (D09 as amended 2026-12-30)

- Supported languages: **French (source and default), English, Arabic (RTL)**.
- Engine and narrative code write **French source text only**. A sentence with variables is a
  `common.text.Message`. Translations live in `translations/floor_NN.py` (backend) and
  `translations/floor_NN.ts` (frontend UI strings).
- The router localises every outgoing string to `{fr, en, ar}`; the browser switches language
  without a server round-trip. No floor hard-codes English or Arabic text.
- A test per floor asserts that every French sentence the floor can emit has EN and AR entries.

---

## 8. Definition of done for a floor

1. Package layout of section 2; `FloorNNGame` implements section 3.
2. Rules match `content/floors/floor_NN.yaml` + approved decisions; deviations listed in the
   floor's task file and ratified in `DECISIONS_APPROVED.md` before merge.
3. Tests: rules (`F NN` cases of `TEST-PLAN.md`), projection privacy (no secret field / number in
   `view()` or events), determinism (replay equals live state), solvability (exhaustive or seeded
   sweep), transition (registry `enter_next` → next floor starts), translations complete.
4. `ruff`, `pytest`, `tsc`, `eslint`, `vitest` green on the PR.
5. Frontend screen under `floor_NN/`, using `shared/` components; no CDN, assets in
   `assets/public/`.

---

## 9. Migration of floors 1–4 (Phase R)

| Task | Change | Done when |
|---|---|---|
| `R-01` | This contract + decisions + phases table | merged |
| `R-02` | `common/floor.py` protocol + registry-driven `Campaign` (no `isinstance`) | all existing tests green |
| `R-03` | Floors 3–4 split into `floor_03/` and `floor_04/` packages behind `FloorGame` | adapter shrinks to the carry conversion only |
| `R-04` | Floor 3 conforms to D03 as ratified (expiration elimination, no timeout INT penalty) | F03 tests updated |
| `R-05` | One relation type across floors: floor 2 builds its D11 exit contract (`floor_02/handoff.py`); session trust bridge deleted. Internal floors 1–2 scale kept (owner proposal P-R05) | impressions identical, no relation number in views |
| `R-06` | Floors 3–4 text moved to FR source + EN/AR catalogues | translation-completeness test green |
| `R-07` | Frontend: floors 3–4 screens moved to `floor_03/`, `floor_04/`; one `Game.tsx` router | no `legacyStyles` scoping hack |
| `R-08` | Ruff debt cleared; CI workflow; LLM decisions saved per action and replayed without the model (R-08b, done) | CI green |

---

## 10. Adding floor 5 (and every later floor)

Floors 5–8 were added this way (prototypes, `P3-F05`–`P3-F08`; F08 is in the working tree,
not committed). Floor 8 is now the end of the playable slice. Floor 6 enters floor 7 through
its unchanged `floor_06/handoff.py::carry_to_floor_seven`. Floor 7 enters floor 8 after its
summary if the player survives; `floor_07/handoff.py::carry_to_floor_eight` forwards characters,
earlier flags and only
`f07.verdict` / `f07.convicted` as new facts. The approved local evidence contract and privacy
exception for the player's own known evidence are recorded in `docs/phases/phase-3/P3-F07.md`.

On 2027-01-01 the owner confirmed integrator approval for F08 to follow this prototype shape
(`docs/DECISIONS_APPROVED.md` §6). The scope and allowed integration files are recorded in
`docs/phases/phase-3/P3-F08.md`; the owner approved dossier text and station mapping before
implementation. 7→8 consumes the unchanged F07 carry. Floor 8 is the temporary end of the
playable slice, with `can_leave=False` until the real floor 9 exists. Its handoff preserves
resources/earlier flags and actual F08 publications, with private read logs and grant records
remaining server-side (only a player's own grants are projected). Private dossier bodies
come only through authorized projection, not pending events or the frontend bundle. No
campaign victory, arrival stub or automatic disclosure follows from this temporary boundary.

Each line below is an existing integration seam; use the new floor's number in its paths.

| Step | File | What |
|---|---|---|
| 1 | `backend/.../floor_05/` | Package of §2: `config.py`, `state.py`, rules, `projection.py`, `engine.py` (`Floor5Game`, a pure engine like floors 1–2), `handoff.py` for floor 6 |
| 2 | `backend/.../floor_05/engine.py` | `Floor5Game.after(floor4, context)` builds the start state from `floor_04/handoff.py::floor5_handoff` (D11 relations, INT, CR, inventory, clearance) |
| 3 | `backend/.../session/floors.py` | Floor 4 entry: `can_leave` when finished and the player survives, `enter_next=Floor5Game.after`; a new `Floor5Game` entry |
| 4 | `backend/.../translations/floor_05.py` + `translations/__init__.py` | EN/AR for every French sentence |
| 5 | `frontend/.../floor_05/FloorFive.tsx` | Screen; one line in `Game.tsx` `SCREENS`; strings via `say` + `translations/floor_05.ts` |
| 6 | `backend/tests/unit/challenges/floor_05/`, `frontend/tests/challenges/floor_05/` | §8 tests, F05 × n = 1..4 |
