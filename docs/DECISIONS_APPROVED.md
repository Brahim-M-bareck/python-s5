# AXIOME — Approved decisions and binding interpretation

**Approval authority:** the project owner, recorded 2026-12-25.
**Normative reference:** `docs/Cahier-des-charges-jeu-2d.md` (CDC) remains the highest authority.
**Override order:** CDC → this file → `AXIOME-docs/` candidate plan (revision 1.1) → `design/` screens.
**Product scope:** the **final product includes all 10 floors, fully playable**, from floor 1 creation to the floor-10 ending. Floor 3 is an internal milestone only (D13). No separate demo ending or arrival stub exists.

`AXIOME-docs/DECISIONS_A_VALIDER.md` is the historical candidate register. Its “Actuel” lines describe the pre-plan audit and are superseded wherever this file records an approval. `AXIOME-docs/decisions.json` is the machine register; Phase 0 task `P0-02` aligns it with the table below.

---

## 1. Approved decisions D01–D17

| ID | Approved option | Binding rule for implementation |
|---|---|---|
| **D01** | **A** — CDC §3.6 objectives | Victor: reach floor 10 with at least one living ally. Lena: reach floor 10 alone. Adrian: cause two alliances to fail without being discovered. Emma: have all four characters reach floor 5. All objectives are checked at the end of every turn. Elimination is defeat; ending the game without achieving the objective is defeat. The five undefined terms below are **PENDING** (section 3); tasks depending on them are `BLOCKED`. |
| **D02** | **A** — CDC §3.6 early ending | The game ends when the human player is eliminated, achieves their objective, or crosses floor 10. All four results are evaluated from the same post-resolution state. Simultaneous achievement/elimination priority is **PENDING** (section 3.6). |
| **D03** | **A** — CDC §3.5 example | Floor 3: each character secretly chooses `cooperate` or `keep_reward`; the door opens if at least two cooperate in the same turn; if nobody cooperates after 5 turns, **the character with the fewest points is eliminated**. The 25-INT collective penalty and emergency exit from the candidate YAML are **rejected**. Definitions of “points”, ties, solo, and isolated cooperation were **ratified on 2026-12-30** (§5.2); the floor-3 handler is no longer blocked. |
| **D04** | **B** | Persistent alliance entity (`ACTIVE` / `CLOSED`) separate from commitments (`PENDING` / `FULFILLED` / `VIOLATED` / `CANCELLED`) and proposals (`PROPOSED` / `ACCEPTED` / `REJECTED` / `EXPIRED` / `FAILED`). Fulfilling a commitment never closes the alliance. Alliance closes on `BREAK_ALLIANCE`, `expires_turn` expiry, or elimination of a member (no new fault on elimination). |
| **D05** | **C**, starting with `COOPERATE_NEXT` and `SHARE_ITEM` | Proposals explicitly name obligors, beneficiaries, `due_turn` (absolute global turn), and `subject_id`, with alliance duration 1–10 turns starting at acceptance. Offers created on turn *t* are answerable from *t+1* and expire at end of *t+3*; impossible offers are rejected. **Obligations made impossible by a floor change or elimination are `CANCELLED` without penalty.** `SUPPORT_VOTE` and `NON_BETRAYAL` are deferred (not active). |
| **D06** | **C** | Betrayal is defined per commitment type using an effects-and-audiences table (section 2.1). Lawful alliance closure with no due violated obligation is not betrayal; free-form dialogue is never a binding contract. Relationship changes affect only authorized observers and are deduplicated per `(event, observer, target, rule)`. |
| **D07** | **B**, after the floor-3 milestone, required in the final product | Manipulation requires a structured incitement offer (`commitment_id`, `requested_behavior`, `due_turn`) explicitly accepted, followed by the recipient's violation of that commitment during the period, with linked IDs and evidence records. LLM narrative judgment is never the rules authority. Simple broken agreements must never be presented as demonstrated manipulation. |
| **D08** | **A** | Strict non-disclosure: agent memories, secret objectives, `world_facts`, and LLM metadata are never sent to the frontend, logs, caches, or assets. A private `TurnPlan` is not a publishable event. |
| **D09** | **A** with templates for negotiation, refusal, bluff, and informal speech — **amended 2026-12-30 (§5.1): FR/EN/AR** | AI visible dialogue is produced by deterministic French realization of authorized intentions and publishable facts. The catalogue must cover negotiation, refusal, bluff (rule-authorized false claims), and informal speech. Human `TALK` free text (1–500 chars, French) remains a player action, validated for size/scoping and escaped on render; it never becomes a binding obligation. |
| **D10** | **A** | Tactical movement: 6 MP, 1 AP, confirm-turn button; keyboard (arrows/ZQSD) or mouse A\* preview (cardinal, N/E/S/O tie-break, max 6 tiles), deterministic server recomputation; no movement onto wall, closed door, off-map, or another character's starting tile; passing through occupied tiles allowed; no dynamic character-to-character collisions; same-destination conflict resolved by stable rotating priority; no swaps; no LLM call per step. |
| **D11** | **A**, provisional and configurable | INT 100 (0–100), CR 5, 6 MP, 1 AP; all actions except `WAIT` cost 1 AP; private/trade interactions Manhattan ≤2 + line of sight, devices ≤1, floor-5 radio exception; initial directional metrics 50/50/0/0 and event deltas are provisional config. **Never display exact trust percentages or the internal relationship matrix**; expose only qualitative impressions (section 2.2). |
| **D12** | **A** | Ratify the ten-floor catalogue in `AXIOME-docs/docs/NARRATIVE.md` and `content/floors/floor_01.yaml`–`floor_10.yaml` (actions, thresholds, votes, stocks, rewards, penalties), atomic group transition of all survivors, rescue exits after penalties, no transition turn, 70-turn ceiling. Floor-3 failure is overridden by D03 A. All ten floors are delivered in the final product. |
| **D13** | **Reject all three candidate options** | **No separate demo ending and no arrival stub.** Floor 3 is only an internal milestone; on resolution (success or D03 elimination outcome) the normal campaign transition leads to **the full floor 4**. `game.finished` and `WON` occur only on genuine campaign endings (D02). `AXIOME-docs/docs/MVP.md` “Fin de démonstration proposée” and the M12 arrival-zone clause are superseded. |
| **D14** | **A** | 15 s persisted from turn acceptance covers AI decision while the service is available (queue/quota waiting included, never reset on recovery); separate SLO for worker/DB outage recovery (numeric value to be approved after trials). Measure ACK, action confirmed, and full turn separately. |
| **D15** | **A** | Autosave each committed turn; browser-held opaque token is the only recovery mechanism (lost token is irrecoverable, disclosed in UI); off-host backups and isolated restore rehearsal required. Numeric RPO/RTO and retention duration are **PENDING** before production (section 3.6); no promise of zero loss with a daily backup. |
| **D16** | **A** | Conditional milestones; no dated commitment until after MVP and resource inventory. Reference machine, provider/model, quotas, cost ceiling, and named owners remain **PENDING** (section 3.6). Eight weeks is not a commitment. |
| **D17** | **A** with an event-by-event audience matrix | Vision Manhattan 6 + line of sight; private messages to participants only; floor-3 dilemma votes revealed after resolution; directional relationship metrics internal. Audiences are computed from event state and frozen (later visibility never retroactively discloses a private event). `docs/specs/AUDIENCE-MATRIX.md` (Phase 0 `P0-05`) is the normative per-event table. |

---

## 2. Derived rules and explicit overrides

### 2.1 Betrayal table (D06 C, initial commitment kinds)

| Situation | Commitment status | Relationship effect (provisional config) | Audience |
|---|---|---|---|
| Due `COOPERATE_NEXT` violated at deadline (not cancelled) | `VIOLATED` | Betrayal: −35 trust / +25 hostility | Authorized observers of the violation event |
| Due `SHARE_ITEM` violated at deadline (not cancelled) | `VIOLATED` | Betrayal: −35 trust / +25 hostility | Authorized observers of the violation event |
| Obligation fulfilled before deadline | `FULFILLED` | Kept promise: +15 trust | Contract participants and authorized observers |
| `BREAK_ALLIANCE` with no due violated obligation | Alliance `CLOSED` | No betrayal penalty | Observers of the closure event |
| Obligation impossible due to floor change (D05) | `CANCELLED` | No penalty | Contract participants |
| Obligation impossible due to elimination (D05) | `CANCELLED` | No penalty | Authorized observers of elimination |
| Member eliminated | Alliance `CLOSED` | No new fault | Authorized observers of elimination |

`SUPPORT_VOTE` and `NON_BETRAYAL` (and their betrayal cases) are deferred; they must not be offered or evaluated. Free-text promises, bluffs, and rumours never create or violate commitments.

### 2.2 Qualitative impressions (D11 + D17)

Exact trust percentages and the 12-pair internal matrix are never rendered. The client receives derived impressions per visible relationship, computed server-side from the outgoing trust/hostility values using provisional configurable thresholds:

| Impression | Provisional derivation | Visual label (design reference) |
|---|---|---|
| `ALLY` | `trust ≥ 65` and `hostility < 30`, or active alliance | `ALLIÉ` |
| `NEUTRAL` | neither ally nor wary nor hostile | `NEUTRE` |
| `WARY` | `suspicion ≥ 40` or `trust ≤ 35` | `MÉFIANT` |
| `HOSTILE` | `hostility ≥ 60` | `HOSTILE` |

Thresholds live in server config; only the impression string crosses the public projection. `design/02_bilan/bilan_epreuve/index.html` exact gauges and `design/03_personnages/integration_moteur/index.html` outline colors are visual references for the impression labels only.

### 2.3 No separate demo ending (D13)

- `POST /games` starts a full campaign at floor 1 (`create-game` accepts `character_id`; scenario is fixed to the ten-floor campaign, `P0-04`).
- `AXIOME-docs/contracts/snapshot.example.json` remains a fixture starting at floor 3; it is not a legal creation state.
- Floor-3 resolution applies D03 A and transitions via the normal `next_floor` path to full floor 4 (`market_deposit`).
- `M12` of `AXIOME-docs/docs/MVP.md` is rewritten as “reload canonical state + restore rehearsal”; the arrival-stub clause is deleted by `P0-02`.

### 2.4 Plan overrides design on numeric conflicts

Where `design/` disagrees with `AXIOME-docs/` on values, the plan wins. Examples already applied: floor-3 kept-reward **+2 CR** (not “+3 CR en secret”), post-resolution vote reveal (not secret), floor-9 **no mandatory sacrifice** (not “Tour sacrifié pour sauver Lena”), floor-10 **plurality vote freedom/control/reveal** (not “persuasion 84%” / decree labels), no exact trust percentages. Visual layout, typography, colour palette, character identity, and map mood may be taken from `design/` as long as they carry no conflicting rule.

### 2.5 Character visual identity: newer HD-2D sheets

The canonical character presentation is `design/03_personnages/fiche_personnages/index.html` (HD-2D, 2026-12-21T21:02:22Z); `design/03_personnages/fiche_personnages/_anciennes_versions/20261221_2059/` is archival only.

**Incompatibilities with tile-based movement, reported as required:**

1. **Style and asset format.** HD-2D is an illustrated showcase (portraits/poses embedded in HTML PNG assets), whereas the authoritative map contract (`AXIOME-docs/docs/TDD.md`, `contracts/definitions.schema.json#map_view`) fixes orthogonal **32×32 px** tiles and `design/03_personnages/integration_moteur/index.html` specifies **48×48 px** sprites with anchor **(24, 46)** and integer scaling 1×/2×/3×. Game-ready four-direction walk, action, and reaction sheets in that exact format do not exist in `design/`; `P2-02` must produce them from the HD-2D identity.
2. **Collision box vs. tile grid.** The 20×12 px collision box is smaller than one 32×32 tile and smaller than the 48×48 sprite. This is **compatible** with D10 A only if the box is presentation-only and authoritative movement stays on tile centers with cardinal A\* and no dynamic character collisions. Y-sorting by feet Y also works, provided it never affects authoritative coordinates.
3. **Spawn slots.** `integration_moteur` defines `SPAWN_01_P1`–`SPAWN_04_P4` **plus `SPAWN_05_RES_A` / `SPAWN_06_RES_B`**, while `TDD.md` and `API.md` authorize only spawn slots **0–3**. The two reserve slots must be dropped or represented as non-spawn props.
4. **Role wording.** The HD-2D sheet labels Lena “TECHNICIENNE” and Adrian “CALCULATEUR”, while `AXIOME-docs/content/characters/*.yaml` and `NARRATIVE.md` define archetypes `solitaire` and `manipulateur`. Costumes/portraits follow HD-2D; personality, voice, and objectives follow the YAML profiles.
5. **Runtime dependencies.** Design HTML relies on remote Tailwind CDN and Google Fonts; no third-party script/CDN may be loaded in the game client (CSP, `SECURITY.md`). Assets must be extracted, licensed/checked, and served locally under `assets/public/`.

### 2.6 Deferred design-only mechanics

The following design-screen mechanics have **no approved rule** and are **deferred** (visual reference only where compatible with the approved floor handler; they must not be implemented as rules):

| Floor | Design screen | Deferred mechanic | Reason |
|---|---|---|---|
| 1 | `coffres_personnels`, `porte_double_verrou` | Extra personal-coffer / double-lock interaction beyond terminal fragment collection and single door | Not in `floor_01.yaml` (`fragment_collection`); visual dressing only |
| 2 | `broyeuse`, `bureau_archiviste` | Shredder / archivist-desk special interactions beyond collect + verify | Not in `floor_02.yaml` (`document_verification`) |
| 3 | `pupitre_veto` | Single veto token that blocks another character's vote | Not in CDC §3.5 or `floor_03.yaml` |
| 3 | `tableau_consequences` | 35% / 62% / 88% uncertainty outcomes and chalk-erasure action | Not in CDC §3.5; deterministic engine required |
| 3 | `map` | “+3 CR en secret” reward | Plan +2 CR, votes revealed after resolution |
| 4 | `banque_dettes` | 3-CR loan with 1-CR interest repayable on floor 5 | Not in `floor_04.yaml` (`market_deposit`); conflicts with global `due_turn` |
| 4 | `marche_noir` | Black-market mechanic beyond priced `buy` / `deposit_energy` | Not in `floor_04.yaml` |
| 5 | `brouilleur` | Radio-jamming action | Not in `floor_05.yaml` (`paired_console`); radio is an authorized channel only |
| 6 | `reserve_cachee`, `tableau_donateurs` | “Secret seal” and shared-ration mechanic beyond protection allocation | Not in `floor_06.yaml` (`protection_allocation`) |
| 7 | `banc_temoin`, `salle_deliberations` | Hammer objection / calling witnesses / “one lie” verdict | `floor_07.yaml` (`evidence_trial`) uses verified evidence + majority vote |
| 8 | `registre_cameras`, `serveur_supprime` | Archived-image reveal / deleted-server mechanic beyond stations and dossiers | Not in `floor_08.yaml` (`station_reveal`) |
| 9 | `tableau_testaments`, `salle_refroidissement` | “Tour sacrifié pour sauver Lena” / mandatory sacrifice | Conflicts with `NARRATIVE.md` §09 “Aucun sacrifice obligatoire” |
| 10 | `siege_axiome`, `miroir_memoire` | “Persuasion 84%” gauge and decree labels A/B/C | `floor_10.yaml` (`final_vote`) uses freedom/control/reveal plurality |
| Bilan | `bilan_epreuve` | Exact trust gauges, “Export the card” share card, ten-floor poster as a data source | D11/D17: no exact internal metrics; no uncontrolled export channel |

### 2.7 Contract gaps C02–C06 promoted to Phase 0 tasks

| Gap | Phase 0 task | Normative output |
|---|---|---|
| **C02** creation & demo exit | `P0-04` | `docs/specs/GAME-CREATION.md` (legal floor-1 creation, four roles, fixed campaign scenario, no demo stub) |
| **C03** options & parameter vocabulary | `P0-05` + `P0-03` | `docs/specs/OPTIONS-CONTRACT.md` + schema parameter types for nested social terms and destination-bound agent options |
| **C04** perception & audiences | `P0-05` + `P0-03` | `docs/specs/AUDIENCE-MATRIX.md` + audience fields; simultaneous movement/raycast conventions |
| **C05** dialogue publication | `P0-06` + `P0-03` | `docs/specs/DIALOGUE-PUBLICATION.md`, `docs/specs/DIALOGUE-TEMPLATES.md` + authorized-intention schema |
| **C06** snapshot restoration | `P0-04` | `docs/specs/RESTORATION.md` (authority of every reconstructible state, restore manifest, `ending` derivation) |

---

## 3. PENDING proposed definitions (not approved)

**Status: PENDING for all subsections in section 3, except 3.1–3.3 (D03), ratified on 2026-12-30 — see §5.2.** These are engineering proposals for ratification; they are **not** approved rules. Every task whose acceptance criteria depend on them is marked `BLOCKED` in `docs/phases/README.md`. No implementer may silently pick one.

### 3.1 D03 — “points” (floor-3 score)

**Proposal P-D03-1:** each active character's `points` at floor-3 expiration equals the number of their own `cooperate` choices on floor 3 (one point per turn cooperated; `keep_reward` and abstention give 0). Points reset to 0 on entering floor 3 and are never carried over. No points are awarded for `keep_reward` CR.

*Alternative to consider:* cumulative challenge score including CR gained or INT retained. The proposal is preferred because it directly matches the cooperation dilemma and requires no new cross-floor state.

### 3.2 D03 — ties on lowest points

**Proposal P-D03-2:** if two or more active characters share the lowest points, eliminate the one with the **lowest integrity**, then **fewest credits**, then the **last character in stable role order** (`victor`, `lena`, `adrian`, `emma`), so the deterministic winner of the tie-break is the earliest role in that order. Elimination happens once, at the end of the fifth floor turn, after success is checked first.

*Alternative to consider:* eliminate all tied characters (harsher, can remove the human player without a single worst choice).

### 3.3 D03 — solo and isolated cooperation

**Proposal P-D03-3:**
- **Solo (one active character):** the CDC's “at least two cooperate” cannot be met. Threshold adapts to `min(2, active_count)`, so one cooperate opens the door. This is the only deviation from the literal CDC wording and must be explicitly approved.
- **Isolated cooperation (1 of ≥2 characters cooperates, never reaching 2):** no success, no reward, no elimination before turn 5; at expiration the points rule (P-D03-1 / P-D03-2) applies.
- **Success on the fifth turn** takes precedence over expiration; if the door opens, no elimination occurs.

### 3.4 D01 — “alone” (Lena's objective)

**Proposal P-D01-1:** Lena is “alone” at the moment she reaches floor 10 if **no alliance is `ACTIVE` involving Lena** and **no other character is `ACTIVE` on floor 10 with her** (eliminated characters do not count). This makes “alone” stricter than “no alliance” and matches the CDC phrase “atteindre le dixième étage seul”.

*Alternative to consider:* “no active alliance” only, allowing other unallied survivors on floor 10.

### 3.5 D01 — “cause an alliance to fail” and “discovered” (Adrian's objective)

**Proposal P-D01-2 (“cause an alliance to fail”):** count one distinct failure per **alliance** `ACTIVE` at the moment an accepted D07 structured incitement (`BREAK_ALLIANCE` or `WITHHOLD_COOPERATION`) leads to either an explicit `BREAK_ALLIANCE` by the incited member or a `VIOLATED` due commitment within `[accepted_turn, due_turn]`, with the required linked IDs present. Two distinct alliances (different `alliance_id`) are required; a single alliance failing twice counts once.

**Proposal P-D01-3 (“discovered”):** Adrian is discovered if a **verified public evidence record** naming Adrian as the inciter is published in `events` with an audience that includes at least one character other than Adrian (or the human player, when Adrian is not the human). Public evidence from floor 7 (`present_evidence`) is the canonical publication path. Mere suspicion, private knowledge, or an unproven accusation does not count. Discovery is permanent for the objective.

*Alternative to consider:* any character believing Adrian manipulated them (subjective, conflicts with engine authority).

### 3.6 Other pending values (non-blocking for Phase 0)

- **D02 simultaneity priority (PENDING):** proposal — evaluate all objectives and eliminations on the same post-resolution snapshot; if human objective achievement and human elimination occur in the same resolution, **elimination wins (LOST)**, and all other characters' results are evaluated normally from that snapshot.
- **D14 outage recovery SLO (PENDING):** numeric recovery target after worker/DB outage, to be set after load tests.
- **D15 RPO/RTO and retention (PENDING):** numeric values before production; MVP runs with autosave + off-host backup + tested restore.
- **D16 resources (PENDING):** team/owners, reference machine, LLM provider/model, quotas, cost ceiling, evaluation budget.

### 3.7 Blocked task list (exact)

| Task | Blocked by |
|---|---|
| ~~`P2-03` Floor-3 handler failure/elimination branch + YAML~~ | ~~P-D03-1, P-D03-2, P-D03-3~~ — unblocked 2026-12-30 (§5.2) |
| `P2-08` Lena & Adrian objective handlers | P-D01-1, P-D01-2, P-D01-3 (and `P3-10` for Adrian) |
| `P2-09` Floor-3 vertical-slice acceptance | `P2-03` (unblocked; waits for its implementation) |
| `P4-08` Final objective/ending conformance | `P2-08`, P-D02 priority, P-D03-1/2 |

Everything else in Phases 0–4 is planned and unblocked, with explicit mocks/contracts for these dependencies.

---

## 4. Approval procedure for the PENDING items

1. Ratify each proposal above (or replace it) in this file with date and approver.
2. Update `AXIOME-docs/decisions.json` and `AXIOME-docs/validate_docs.py` accordingly (task `P0-02` / integrator).
3. Update the affected schemas, YAML, and tests in the same revision.
4. Only then remove the `BLOCKED` status from the tasks in section 3.7.

---

## 5. Owner decisions recorded on 2026-12-30

Recorded by the integrator on the project owner's instruction. They supersede the matching lines
above. Context: floors 1–4 exist as working prototypes on `integration/floors-3-4`, built before the
Phase 0 contracts; Phase R (`docs/phases/README.md`) consolidates them.

### 5.1 D09 amended — three languages

- The game ships in **French (source language and default), English, and Arabic (RTL)**.
- Engine and narrative code produce French source text only (deterministic templates, as D09 A);
  English and Arabic are translation catalogues applied server-side before sending, so the client
  can switch language without a server call. No floor hard-codes English or Arabic text.
- Human `TALK` free text may be written in any of the three languages (1–500 chars), is escaped on
  render, and still never creates an obligation.
- Floors 3–4 currently emit Arabic only: this is a known gap fixed by task `R-06`.

### 5.2 D03 definitions ratified (owner delegated the choice to the integrator)

- **P-D03-1, P-D03-2, P-D03-3 are approved as written** in §3.1–§3.3 (points = own `cooperate`
  choices on floor 3; tie-break lowest INT → fewest CR → stable role order; threshold
  `min(2, active_count)`; success on turn 5 takes precedence over expiration).
- At expiration without success, **exactly one character is eliminated** per P-D03-2 and the
  campaign transitions normally to floor 4 (D13). The prototype's “−10 INT to every active
  character on timeout” is **rejected** (same reason as the rejected 25-INT collective penalty).
- The prototype's four-symbol **puzzle is kept as an additional, local way to open the door**
  (a correct submission opens it, solver +3 CR, three wrong submissions −10 INT to the submitter
  once). It never replaces the CDC rule: the door also opens as soon as `min(2, active)` characters
  cooperate in the same turn.
- `abstain` counts as “not cooperating” (0 points). Votes remain hidden until resolution (D17).
- Implementation: task `R-04`. `P2-03` is unblocked and merged into `R-04`.

### 5.3 Phase table updated to reality

`docs/phases/README.md` now records the floors 1–4 prototypes and adds Phase R (consolidation)
before any new floor work. New floors (5–10) follow `docs/specs/FLOOR-CONTRACT.md`.

---

## 6. Floor-8 prototype decisions recorded on 2027-01-01

The project owner confirmed integrator approval to follow the F07 prototype precedent and
explicitly authorized updating P3-F08 and related documentation. `P3-F08` is marked
`PROTOTYPE` for this approved scope. The owner subsequently approved the four dossier texts
and station mapping before implementation (same date); consistency with the character profiles
and narrative was checked before use. P2-01/P2-02 are deferred for this
prototype only. The final ten-floor product and its target-platform requirements are unchanged.

- Four fixed, server-side dossiers map to the four stations and characters. The existing YAML
  narrative fragments remain the public activation content. The authored dossiers concern the
  gap between initial consent and the experiment; they are not exports of secret objectives,
  agent memories, raw `world_facts` or LLM data (D08/D09).
- Only a dossier's owner may publish it, after reading it. Reading does not require station
  activation. A direct, permanent, non-transferable grant authorizes reading only; it does not
  automatically read or publish anything.
- An eliminated character's unpublished dossier is sealed, including for grantees. Already
  published dossiers stay public; prior event audiences remain frozen (D17).
- Audiences: read → reader only; grant → owner and grantee; activation/publication → public;
  rejection → requester only. Authorized private dossier content is delivered through projection,
  not through events stored in sessionStorage and not in the frontend bundle. Dossier translations
  also stay server-side; French remains the source language, with EN/AR catalogues (§5.1).
- Maintain a local read log. Validate actions against the start-of-turn state, count duplicates
  once, then check completion. Agent policy must allow an opportunity to read before rushing
  three station activations; this adds no new player-action restriction or success threshold.
- Preserve the incoming campaign carry and prepare an F08 handoff including actual publications.
  Until the real F09 exists, F08 ends at its summary. This approved temporary slice boundary is
  neither campaign victory nor a floor-9 arrival stub. Final delivery requires normal/rescue
  survivor transitions into the real floor 9 (D12/D13).

The exact allowed files, local audience table, handoff obligations and tests are recorded in
`docs/phases/phase-3/P3-F08.md`. Shared schemas, content YAML and toolchain remain unchanged in
this prototype. No outstanding D01/D02 PENDING proposal is resolved by these decisions.

Approved mapping: `station_victor` → Victor (Les limites de la prévision), `station_lena` →
Lena (Les limites de l'autonomie), `station_adrian` → Adrian (Les limites de l'influence),
`station_emma` → Emma (Les limites du soin). Each uses the corresponding fragment in the
existing YAML order. The approved dossier content is rendered as French source with backend-only
EN/AR translations; publication of Adrian's dossier does not constitute proof of manipulation.
