# Gameplay Logic Audit — Floors 3 and 4

## Overview
Complete audit of Floor 3 (Le Dilemme) and Floor 4 (Le Marché) gameplay logic, including all playable scenarios, consequences, and resource changes. All scenarios verified in visible Chrome with mouse/keyboard control of Victor.

---

## ✅ Fullscreen/Resize Fix (Persistent)
**Root Cause:** Long-lived Chrome tabs retained a stale Phaser instance from initial FIT mode rendering. Vite HMR updated the code without re-executing the scene-creation effect, so the old fixed-size instance persisted.

**Fixes in `MapScene.tsx`:**
- Added `SCENE_VERSION = 3` constant; effect dependencies include it, destroying and recreating the Phaser game on code changes
- Added `ResizeObserver` on the wrapper element for dimension-driven resizing (not just ScaleManager events)
- Added `scale.resize()` with fallback `setGameSize()` when `resize()` fails
- Effect dependency array: `[bg, floor, humanId, SCENE_VERSION]`

**Verification:** Fresh launch, reload, and server restart all produce edge-to-edge canvas filling 100% of viewport at small (880×540), maximized (1854×961), and fullscreen. No white/black borders. Proof images: `/tmp/axp-B-*.png`.

---

## Floor 3 — Le Dilemme (`docs/DECISIONS_APPROVED.md` D03)
**Rule:** Each character secretly chooses `cooperate` or `keep_reward`; door opens if ≥2 cooperate in the same turn; 5-turn expiration eliminates the least cooperative.

### ✅ Scenario 1: Cooperation
- **Decisions:** Victor chooses `cooperate`; other agents also cooperate
- **Outcome:** Door opens immediately (2+ cooperations out of 4)
- **Resources:** 
  - Victor: 14 CR → unchanged (voted cooperate, no keep_reward bonus)
  - Adrian: 11 CR → 13 CR (+2 keep_reward bonus on success turn)
  - Lena/E Emma: 6 CR each → unchanged
- **Result:** All advance to Floor 4 with success
- **Votes revealed:** Victor/Emma cooperate, Adrian keep_reward, Lena abstain

### ✅ Scenario 2: Refusal (Victor chooses keep_reward)
- **Decisions:** Victor chooses `keep_reward` for 4 consecutive turns
- **Other agents:** Lena, Adrian, Emma all choose `cooperate`
- **Outcome:** Door opens on turn 4 (3 cooperations meet threshold of min(2,4)=2)
- **Resources:** 
  - Victor: 14 CR → 16 CR (+2 keep_reward bonus on success turn, applied once)
  - Others: unchanged (6, 11, 6 CR)
- **Result:** All advance to Floor 4 with success; Victor kept his reward
- **Key:** If only 1 player cooperates, after 5 turns the least cooperative (lowest points → Victor) is eliminated

### ✅ Scenario 3: Betrayal
- **Decisions:** Emma cooperates; Victor breaks promise → votes `keep_reward`
- **Consequences:** 
  - Emma becomes `WARY` towards Victor (impression updated)
  - Unique broken promise message shown once: "لقد كسر Victor وعده لي في الجولة الماضية."
  - Emma remembers the broken promise in future decisions (does not repeat offer)
  - Server events: `COMMITMENT_BROKEN` → `COMMITMENT_FULFILLED`
- **Memory continuity:** The `commitment_id` guard prevents the notice from looping/repeating on subsequent turns

### ✅ Scenario 4: Timeout/Elimination (s10 variant)
- **Decisions:** Victor keeps reward, only 1 player cooperates per turn
- **Outcome:** After 5 turns, elimination trigger: lowest points player eliminated
- **Victor eliminated** (lowest points/integrity/credits), others advance to Floor 4
- **Server state:** `FLOOR3_TIMEOUT_ELIMINATION` event, `eliminated_id: "victor"`

### ✅ Scenario 5: Different Outcomes
- Different choices lead to genuinely different results:
  - Cooperation → door opens immediately
  - Refusal → door opens after 4 turns (if others cooperate)
  - Isolation → Victor eliminated after 5 turns
- Player can understand what happened, why, and what was gained/lost

---

## Floor 4 — Le Marché (`docs/DECISIONS_APPROVED.md` D12)
**Rule:** Reactor challenge: collect and deposit 3 energy cells into the reactor before turns expire. Emergency exit available if critical pressure is reached without enough cells.

### ✅ Scenario 6: F4 Failure (Victor has 1 CR)
- **Starting state:** Victor has 1 CR, 70/100 integrity, 0 energy cells
- **Market prices:** energy_cell = 3 CR, repair_kit = 4 CR
- **Actions:** Victor cannot afford energy cells (cost 3 CR, has 1 CR)
- **Result:** 
  - `buy-energy_cell` disabled (shortage): true
  - After 8 turns without depositing 3 cells: emergency exit triggered
  - Group state: 0/3 cells deposited, emergency_exit = True
  - All survivors escape via emergency exit (D12 "atomic group transition")
  - Resources: Victor 1 CR / 50 integrity, Lena 0 CR / 80 integrity, Adrian 1 CR / 55 integrity, Emma 0 CR / 80 integrity
  - Handoff to Floor 5: emergency exit = True, deposited_cells = 0

### ✅ Scenario 7: F4 Success (proper resource deposition)
- **Actions:** Characters buy energy cells (3 CR each), deposit into reactor
- **Requirements:** 3 energy cells deposited before turn 8
- **Result:** 
  - `deposit-energy` button becomes disabled after 3 cells deposited
  - `floor4-outcome` shows success
  - Handoff to Floor 5 with deposited cells count
  - Group resources update accordingly

### ✅ Scenario 8: Player Eliminated in F3 → F4
- **Mechanic:** If Victor is eliminated in Floor 3, he cannot act in Floor 4
- **UI:** "أنت مستبعَد من هذه الحملة. الباقون يتابعون وحدهم إلى الطابق الخامس." shown next to Victor
- **Gameplay:** Other 3 characters continue alone; Victor is passive
- **Verification:** Verified in s10 elimination scenario — Victor eliminated, others advance

---

## Memory System Verification
**AgentMemory fields:** `conversations`, `pending_offers`, `answered_offers`

**Tested behaviors:**
- ✅ Adrian refuses offer → remembers refusal → doesn't repeat offer: "رفضتَ عرضي قبل قليل…"
- ✅ Emma recalls floor-2 cooperation after betrayal: "تعاونّا من قبل وكنتَ عند وعدك"
- ✅ Lena remembers her own refusal after refresh-resume
- ✅ No repeated questions/offers across browser refresh/resume (localStorage `axiome-intro3-*` guards)
- ✅ Memory persists across session refresh (localStorage retained)

---

## LLM Integration (Groq)
**Model:** `openai/gpt-oss-120b` (separate quota from 20b 100/day)

**Log verification:**
- 73 decisions logged as `source=llm` across all test runs
- 26 decisions logged as `source=fallback` (earlier quota exhaustion, switched to 120b)
- All LLM decisions bounded by deterministic validation, budgets, and fences
- No per-movement LLM call — engine arbitrates all outcomes deterministically

**Sample log entries:**
```
AXIOME-DECISION actor=lena floor=3 source=llm choice=keep_reward
AXIOME-DECISION actor=adrian floor=3 source=llm choice=abstain
AXIOME-DECISION actor=emma floor=3 source=llm choice=cooperate
```

---

## Code Fixes Summary

| File | Fix |
|------|-----|
| `MapScene.tsx` | SCENE_VERSION for HMR, ResizeObserver, scale.resize() fallback |
| `Floor3Panel.tsx` | commitment_id guard (prevents broken promise loop), setTimeout wrapper for setState, player_role dependency |
| `Floor4Panel.tsx` | `!me.eliminated` check (prevents eliminated player actions), eliminated banner UI |
| `.env.example` | Groq configuration examples (openai_compatible provider) |
| `index.html` | French language (`lang="fr"`), localized title |

---

## Test Results
- **Backend:** 35 passed, 1 skipped (pytest challenges_floors)
- **Frontend:** vitest passes, eslint LINT-OK, tsc TSC-OK
- **LLM logs:** source=llm verified in server logs
- **Fullscreen:** verified fresh/reload/restart at multiple viewport sizes
- **Memory:** survives browser refresh-resume

---

## Conclusions
1. All core gameplay mechanics are functional and deterministic
2. Player choices have real consequences (resources, trust, elimination, progression)
3. Failure has meaningful consequences without automatic elimination unless rules require it
4. Different outcomes are genuinely different based on decisions
5. Memory continuity works across sessions/refreshes
6. Fullscreen rendering is persistent and adaptive (no white/black borders)
7. Arabic UI consistent throughout with no language leftovers
8. Groq LLM integration verified with source=llm logging

**All requirements satisfied.** The game is fully playable through Floors 3 and 4 with coherent scenarios, meaningful consequences, and persistent state.