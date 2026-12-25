# دليل الفريق — AXIOME

## 1. مقدمة

مشروع **AXIOME** لعبة 2D كاملة من 10 طوابق (من إنشاء اللعبة في الطابق 1 حتى النهاية في الطابق 10)، بـ `Python/FastAPI` و`React + Phaser` و`PostgreSQL` و`Docker`، مع `REST + WebSocket`. **المحرك (engine) هو من يقرر كل القواعد**، و`LLM` يقترح قرارات فقط ولا يقرر النتائج، ولا تخرج أي معلومات سرية إلى `frontend` أو السجلات.

العمل مقسّم إلى 5 مراحل (`Phase 0` إلى `Phase 4`)، و**المراحل تعمل بالترتيب**، لكن داخل كل مرحلة عدة مهام تعمل بالتوازي لأن كل مهمة تملك ملفات خاصة بها فقط (لا يتشارك اثنان في ملف واحد). لذلك لا نوزّع مرحلة كاملة على شخص واحد؛ نوزّع **مسارات عمل (tracks)** تستمر عبر المراحل بحيث ينتقل كل شخص من مهمة إلى التي تليها بأقل انتظار.

المرجع الأعلى: `docs/Cahier-des-charges-jeu-2d.md` ← `docs/DECISIONS_APPROVED.md` ← `AXIOME-docs/` ← `design/` (مرئي فقط). اقرأ `AGENTS.md` قبل أي مهمة.

> ملاحظة عن الجداول أدناه: `Status` و`Dependencies` مأخوذان حرفياً من `docs/phases/README.md` وملفات المهام. أمّا `Skills` و`Size` فتقدير عملي (`S/M/L`) مشتق من `Allowed files` و`Tests` في ملف كل مهمة، لأن ملفات المهام لا تحتوي حقلَي الحجم والمهارات.

---

## 2. المراحل والمهام

### Phase 0 — الأساس المشترك

**الهدف:** تثبيت القرارات المعتمدة والمواصفات والـ schemas والأدوات والأنواع المشتركة قبل كتابة الكود. بعد دمج `P0-07` و`P0-08` و`P0-09` يصبح الأساس مجمداً (`frozen`) ولا يُعدّل إلا عبر integrator.

**قبل البدء:** `P0-01` (`DONE`): اعتماد D01–D17 وكل الطوابق العشرة وقواعد `AGENTS.md`.

**التسليم:** مواصفات `docs/specs/*`، و`AXIOME-docs/contracts/*.schema.json`، و`content YAML` + `validate_docs.py`، و`CI` + toolchain، وshared types + deterministic mocks.

| ID | Description | Skills | Dependencies | Size | Status |
|---|---|---|---|---|---|
| `P0-01` | Codify approved decisions and shared contributor rules | Docs, D01–D17 | — | S | `DONE` |
| `P0-02` | Align decision registry and plan document headers | Docs, `validate_docs.py` | `P0-01` | S | `READY` |
| `P0-03` | Align JSON Schemas and example fixtures | JSON Schema, contracts | `P0-01` | S | `READY` |
| `P0-04` | Specify game creation, campaign lifecycle and restoration authority (C02 + C06) | Docs, specs | `P0-01` | S | `READY` |
| `P0-05` | Specify options vocabulary and event-by-event audience matrix (C03 + C04) | Docs, privacy/audience | `P0-01` | S | `READY` |
| `P0-06` | Specify dialogue publication pipeline and French template catalogue (C05 + D09) | Docs, French templates | `P0-01` | S | `READY` |
| `P0-07` | Align content YAML and document validator | Content YAML, `validate_docs.py` | `P0-02`, `P0-03`, `P0-04`, `P0-05`, `P0-06` | M | `READY` |
| `P0-08` | Shared toolchain, coding standards and CI | Python/Node toolchain, `CI`, `compose.yaml` | `P0-01` | M | `READY` |
| `P0-09` | Shared generated types and deterministic mocks | Python/TS types, `pytest`/`vitest` mocks | `P0-03`, `P0-04`, `P0-05`, `P0-06` | M | `READY` |

### Phase 1 — المحرك والمنصة والواجهة الأساسية

**الهدف:** بناء `pure engine` حتمي (deterministic) و`DB` و`API/WS` و`worker` و`LLM/agents` و`perception` وواجهة `Phaser/React`. هذه هي اللبنة التي تعتمد عليها كل الطوابق لاحقاً.

**قبل البدء:** `P0-07` و`P0-09` (لكل مهمة أيضاً مواصفاتها من Phase 0، مثل `P0-05` و`P0-08`).

**التسليم:** 9 مسارات متوازية: محرك القرارات، `Alembic` + repositories، `FastAPI` + `WebSocket`، منسّق الأدوار مع `lease/fence` واستعادة، `LLM adapters`، ذاكرة و`prompts`، `projections`، خريطة `Phaser`، وواجهة `React`.

| ID | Description | Skills | Dependencies | Size | Status |
|---|---|---|---|---|---|
| `P1-01` | Pure domain model and deterministic turn engine | Python domain, deterministic engine, `pytest` | `P0-07`, `P0-09` | L | `WAITING` |
| `P1-02` | Database schema, Alembic migrations and repositories | `PostgreSQL`, SQLAlchemy, `Alembic` | `P0-04`, `P0-09` | M | `WAITING` |
| `P1-03` | FastAPI REST and WebSocket layer | `FastAPI`, `REST + WebSocket` | `P1-01`, `P1-02`, `P0-05` | M | `WAITING` |
| `P1-04` | Turn coordinator, job queue, lease/fence and recovery | Python async, queue, recovery | `P1-01`, `P1-02`, `P1-05` | L | `WAITING` |
| `P1-05` | LLM provider adapters, budget reservations and fallback driver | `LLM adapters`, budgets/fallback | `P0-09` | M | `WAITING` |
| `P1-06` | Agent observation, prompt construction and deterministic memory | `prompts`, agent memory, Python | `P0-05`, `P0-09`, `P1-05` | M | `WAITING` |
| `P1-07` | Perception, audience projections and relationship deltas | perception, audience matrix | `P0-05`, `P0-09` | M | `WAITING` |
| `P1-08` | Phaser tilemap renderer, camera, A* preview and input | `Phaser`, `Tiled`, `A*`, TypeScript | `P0-08`, `P0-09` | L | `WAITING` |
| `P1-09` | React shell, HUD, dialogue box, inventory and history | `React`, state/HUD, TypeScript | `P0-08`, `P0-09` | L | `WAITING` |

### Phase 2 — معلم الطابق 3 وأنظمة الاجتماع والحوار

**الهدف:** إنجاز الطابق 3 كمعلم داخلي (normal transition إلى الطابق 4 بدون demo ending وفق D13)، مع أصول `HD-2D` وخريطة `Tiled`، وعقود اجتماعية، وقناة حوار بالفرنسية، وإطار الأهداف (`objectives`).

**قبل البدء:** نواة Phase 1 (`P1-01`، `P1-06`، `P1-07`، `P1-08`) ومواصفات Phase 0. المهام `P2-03` و`P2-08` و`P2-09` هي `BLOCKED`: لا تبدأ إلا بعد مصادقة مالك `docs/DECISIONS_APPROVED.md` §3 على `PENDING` (`RATIFY-D01-PENDING` وD03).

**التسليم:** خريطة وsprites الطابق 3، `secret_cooperation` + لوحة التحدي، `alliances/commitments/betrayal`، كتالوج الحوار، `objectives` (Victor/Emma)، وقبول الـ vertical slice.

| ID | Description | Skills | Dependencies | Size | Status |
|---|---|---|---|---|---|
| `P2-01` | Shared tileset pipeline and floor-3 Tiled map | `Tiled`, map export, assets | `P0-09`, `P1-08` | M | `WAITING` |
| `P2-02` | HD-2D character sheets adapted to game-ready sprites | `HD-2D` sprites, asset spec | `P0-01`, `P1-08` | M | `WAITING` |
| `P2-03` | Floor-3 secret_cooperation handler and failure/elimination branch | Python handler, `pytest` | `P0-07`, `P1-01` | M | `BLOCKED` |
| `P2-04` | Floor-3 challenge UI panel and post-resolution reveal | `React` challenge UI, `vitest` | `P0-09` | S | `READY` |
| `P2-05` | Social contracts: alliances, initial commitments, betrayal and cancellation | Python social rules, `pytest` | `P0-05`, `P1-01`, `P1-07` | M | `WAITING` |
| `P2-06` | Dialogue publication pipeline and French template catalogue | Python, French templates, `pytest` | `P0-06`, `P1-06`, `P1-07` | M | `WAITING` |
| `P2-07` | Objective evaluation framework and Victor/Emma handlers | Python objectives, `pytest` | `P0-07`, `P1-01` | M | `WAITING` |
| `P2-08` | Lena and Adrian CDC objective handlers | Python objectives, `pytest` | `P2-07`, `P3-10`, `RATIFY-D01-PENDING` | S | `BLOCKED` |
| `P2-09` | Floor-3 vertical-slice acceptance (internal milestone, no demo ending) | E2E, `pytest`/Playwright, MVP | `P2-01`, `P2-02`, `P2-03`, `P2-04`, `P2-05`, `P2-06`, `P2-07` | M | `BLOCKED` |

### Phase 3 — الطوابق المتبقية (1، 2، 4–10) وD07 والصوت

**الهدف:** إكمال الطوابق التسعة المتبقية (كل طابق = YAML + خريطة `Tiled` + handler + UI + اختبارات `Fxx`)، وإضافة `D07 structured incitement` وسلسلة الأدلة، والصوت المحلي. لا يعتمد هذا Phase على `D03 PENDING`.

**قبل البدء:** `P2-01` و`P2-02` لمعظم المهام؛ `P3-F07` يحتاج أيضاً `P3-10`، و`P3-11` يحتاج `P1-08` + `P2-02`.

**التسليم:** الطوابق العشرة قابلة للعب بالكامل، وآلية التحريض/slint الأدلة، و`SFX` وambient مع `mute`.

| ID | Description | Skills | Dependencies | Size | Status |
|---|---|---|---|---|---|
| `P3-F01` | Floor 1 — Le Réveil (`fragment_collection`) | Full-stack floor: Python + React + Tiled/YAML | `P2-01`, `P2-02` | M | `WAITING` |
| `P3-F02` | Floor 2 — Les Secrets (`document_verification`) | Full-stack floor: Python + React + Tiled/YAML | `P2-01`, `P2-02` | M | `WAITING` |
| `P3-F04` | Floor 4 — Le Marché (`market_deposit`) | Full-stack floor: Python + React + Tiled/YAML | `P2-01`, `P2-02` | M | `WAITING` |
| `P3-F05` | Floor 5 — Le Labyrinthe (`paired_console`) | Full-stack floor: Python + React + Tiled/YAML | `P2-01`, `P2-02` | M | `WAITING` |
| `P3-F06` | Floor 6 — La Pénurie (`protection_allocation`) | Full-stack floor: Python + React + Tiled/YAML | `P2-01`, `P2-02` | M | `WAITING` |
| `P3-F07` | Floor 7 — Le Tribunal (`evidence_trial`) | Full-stack floor + evidence chain | `P2-01`, `P2-02`, `P3-10` | M | `WAITING` |
| `P3-F08` | Floor 8 — La Vérité (`station_reveal`) | Full-stack floor: Python + React + Tiled/YAML | `P2-01`, `P2-02` | M | `WAITING` |
| `P3-F09` | Floor 9 — Le Sacrifice (`energy_contribution`) | Full-stack floor: Python + React + Tiled/YAML | `P2-01`, `P2-02` | M | `WAITING` |
| `P3-F10` | Floor 10 — Le Jugement (`final_vote`) | Full-stack floor: Python + React + Tiled/YAML | `P2-01`, `P2-02` | M | `WAITING` |
| `P3-10` | D07 structured incitement and evidence chain | Python, manipulation rules, `pytest` | `P2-05`, `P2-06` | M | `WAITING` |
| `P3-11` | Local SFX, ambient audio and mute control | Audio assets, frontend audio, `vitest` | `P1-08`, `P2-02` | S | `WAITING` |

### Phase 4 — التحقق الشامل والنشر

**الهدف:** اختبار المرور الكامل على 10 طوابق (normal/rescue)، الأداء والاحمال، الاستعادة، تدقيق السرية، النشر الإنتاجي، التوازن، والتوثيق النهائي.

**قبل البدء:** `P2-09` وكل `P3-F*` من أجل `P4-01`؛ و`P4-08` (`BLOCKED`) يحتاج `P2-08` + `RATIFY-D02-PENDING`.

**التسليم:** حملة E2E معتمدة، تقارير `PERF`/`PRIVACY`/`BALANCE`، `RESTORE-RUNBOOK.md`، `compose.prod.yaml`، والتوثيق النهائي.

| ID | Description | Skills | Dependencies | Size | Status |
|---|---|---|---|---|---|
| `P4-01` | Full 10-floor traversal E2E and normal/rescue paths | E2E, `pytest`, Playwright | `P2-09`, `P3-F01`, `P3-F02`, `P3-F04`, `P3-F05`, `P3-F06`, `P3-F07`, `P3-F08`, `P3-F09`, `P3-F10` | L | `WAITING` |
| `P4-02` | Performance and load qualification | Load testing, Chrome/Phaser profiling | `P4-01` | M | `WAITING` |
| `P4-03` | Reliability, recovery and restore rehearsal | Reliability, `PostgreSQL` restore | `P4-01`, `P0-04` | M | `WAITING` |
| `P4-04` | Confidentiality audit and audience-matrix conformance | Security/privacy audit, asset scan | `P4-01`, `P2-06` | M | `WAITING` |
| `P4-05` | Production deployment, TLS reverse proxy and backups | `Docker`, TLS proxy, backups | `P4-03` | M | `WAITING` |
| `P4-06` | Balance simulation and playtest | Simulation, balance, `pytest` | `P4-01` | M | `WAITING` |
| `P4-07` | Final technical documentation and release notes | Technical docs | `P4-02`, `P4-04`, `P4-05`, `P4-06` | S | `WAITING` |
| `P4-08` | Final objective predicates and ending-order conformance | E2E objectives conformance | `P4-01`, `P2-08`, `RATIFY-D02-PENDING` | S | `BLOCKED` |

---

## 3. مسارات العمل (Work Tracks)

كل مسار يملك سلسلة مهام متتابعة عبر المراحل، والملفات بين المسارات منفصلة (`disjoint`). المهام المعلّمة بـ `*` هي `BLOCKED` وتنتظر مصادقة المالك فقط؛ لا تبدأها بنفسك.

| Track | Name | المسار عبر المراحل |
|---|---|---|
| A |  | **Specs & Objectives:** `P0-02` → `P0-04` → `P0-05` → `P0-06` → `P0-07` → `P2-07` → `P2-08`* → `P3-F02` → `P4-08`* |
| B |  | **Contracts & Social rules:** `P0-03` → `P0-09` → `P1-07` → `P2-05` → `P3-10` → `P3-F07` → `P4-04` |
| C |  | **Toolchain / DB / API / Ops:** `P0-08` → `P1-02` → `P1-03` → `P3-F04` → `P4-03` → `P4-05` |
| D |  | **Engine & Worker:** `P1-01` → `P1-04` → `P2-03`* → `P3-F05` → `P4-06` |
| E |  | **LLM / Agents / Dialogue / Perf:** `P1-05` → `P1-06` → `P2-06` → `P3-F09` → `P4-02` |
| F |  | **Phaser, Maps & Assets:** `P1-08` → `P2-01` → `P2-02` → `P3-F01` → `P3-F08` → `P3-11` |
| G |  | **React UI & E2E:** `P1-09` → `P2-04` (بعد `P0-09`) → `P3-F10` → `P2-09`* → `P4-01` → `P4-07` |

كل طابق في Phase 3 موزّع على مسار واحد فقط، وتحتاج كل مهمة `P3-F*` إلى `P2-01` + `P2-02` من المسار F أولاً. إذا زاد عدد المتطوعين عن 7، يمكن تقسيم مهام الطوابق في Phase 3 بينهم (طابق واحد لكل شخص، ملفات منفصلة تماماً) أو الانضمام لمراجعة الـ PRs.

---

## 4. ابدأ اليوم (Start today)

المهام التي لا تعتمد إلا على `P0-01` (`DONE`) ويمكن تنفيذها بالتوازي فوراً هي **6 مهام فقط**:

- Track A: `P0-02`، `P0-04`، `P0-05`، `P0-06`
- Track B: `P0-03`
- Track C: `P0-08`

**تنبيه:** العدد **أقل من عدد المسارات (7)**. ما يفعله بقية الفريق الآن:

- **Track D وE وF وG:** لا تبدأ كوداً بعد؛ اقرأ `AGENTS.md` و`docs/Cahier-des-charges-jeu-2d.md` و`docs/DECISIONS_APPROVED.md` و`AXIOME-docs/docs/TDD.md` و`CONVENTIONS.md` و`API.md` و`TEST-PLAN.md`، وراجع `design/README.md` كمرجع بصري فقط. جهّز قائمة بـ `Allowed files` واختبارات مهامك، وشارك في مراجعة PRs الخاصة بـ Phase 0.
- ملاحظة: `P2-04` موسومة `READY` في `docs/phases/README.md` لكنها تعتمد على `P0-09` الذي لم يُدمج بعد؛ تبدأ بعد اكتمال `P0-09`.
- بعد دمج هذه المهام الـ 6 تفتح مباشرة: `P0-07` (Track A) و`P0-09` (Track B)، وبعدها تبدأ Phase 1 بالتوازي في 9 مسارات.

---

## 5. طريقة العمل (How to work)

1. **اعتمد المهمة:** اقرأ `AGENTS.md` و`docs/DECISIONS_APPROVED.md` و`docs/phases/README.md` وملف مهمتك `docs/phases/phase-N/TASK-ID.md`. تأكد أن الحالة `READY` وكل الاعتمادات `DONE` وأن المهمة غير محجوزة، ثم أعلن `TASK-ID` + اسمك في قناة التنسيق.
2. **أنشئ branch واحداً لكل مهمة** ولا تلمس إلا الملفات المذكورة تحت `Allowed files` في ملف المهمة. إن احتجت ملفاً خارجها: توقف وأبلغ الـ integrator، ولا تعدّل عقداً أو ملفاً مشتركاً.
3. **سلّم ملف المهمة إلى أداة AI** مع الـ prompt الجاهز أدناه (استبدل `TASK-ID` بمعرّف مهمتك).
4. **اختبر:** شغّل اختبارات قسم `Tests` في ملف المهمة (`ruff`/`mypy`/`pytest` للـ backend، `tsc`/`eslint`/`vitest` للـ frontend، `python3 -B AXIOME-docs/validate_docs.py` للوثائق). تحقّق من الحتمية وعدم تسريب المعلومات السرية وعدم وجود نسب ثقة رقمية.
5. **افتح PR واحداً** مع قائمة `Acceptance criteria` ومخرجات الاختبارات، ثم اطلب review. **لا تعدّل** `docs/phases/README.md`؛ الـ integrator يحدّث الحالة عند الدمج. لا تدمج قبل اكتمال اعتماداتك. مهام `BLOCKED` لا تبدأ قبل مصادقة المالك في `docs/DECISIONS_APPROVED.md` §3.

**Prompt جاهز للصق في أي أداة AI:**

```text
أنت تعمل على مهمة واحدة فقط: TASK-ID (استبدلها بمعرّف المهمة).
اقرأ أولاً وبالترتيب: docs/phases/phase-N/TASK-ID.md، ثم AGENTS.md، ثم docs/phases/README.md،
ثم docs/Cahier-des-charges-jeu-2d.md و docs/DECISIONS_APPROVED.md، ثم المراجع المذكورة في ملف المهمة.

القواعد الملزمة:
- لا تعدّل أي ملف خارج قسم "Allowed files" في docs/phases/phase-N/TASK-ID.md، ولا تعدّل docs/phases/README.md.
- التزم بـ Contracts و Temporary mocks المذكورة في ملف المهمة؛ لا تضعف عقداً نازلاً (downstream) ولا تخترع قاعدة جديدة.
- المحرك يقرر القواعد، والـ LLM لا يقررها؛ لا تضف per-movement LLM call.
- لا تخرج secrets أو world_facts أو memories أو أهداف خاصة أو LLM prompts/responses أو رسائل خاصة إلى frontend/logs/caches/assets.
- لا تضع نسب ثقة رقمية أو مصفوفة العلاقات الداخلية في أي واجهة أو تصدير أو سجل.
- النصوص داخل اللعبة بالفرنسية، والأصول محلية من assets/public/ فقط (لا CDN ولا خطوط بعيدة).
- إذا وجدت تعارضاً أو ملفاً غير مملوك أو اعتماداً غير موثّق: توقف وأبلغني، ولا تخمّن.

نفّذ Acceptanc criteria وشغّل كل اختبارات قسم "Tests" في ملف المهمة (ruff / mypy / pytest للـ backend؛
tsc / eslint / vitest للـ frontend؛ python3 -B AXIOME-docs/validate_docs.py للوثائق) وأعطني النتيجة.
```
