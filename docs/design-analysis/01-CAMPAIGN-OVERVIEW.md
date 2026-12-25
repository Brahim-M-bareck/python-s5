# AXIOME — Vue d'ensemble de la campagne des dix étages

**Sources :** `docs/Cahier-des-charges-jeu-2d.md` (§1–§3.7), `docs/DECISIONS_APPROVED.md` (D01–D17, §2, §3), `AXIOME-docs/docs/NARRATIVE.md` (synopsis, profils, catalogue, §01–§10), `AXIOME-docs/content/floors/floor_01.yaml`–`floor_10.yaml`, `AXIOME-docs/content/characters/*.yaml`, `docs/phases/README.md`.

**Périmètre contractuel :** le produit final contient **les dix étages entièrement jouables**, de la création à l'étage 1 jusqu'à la fin de campagne à l'étage 10 (D12 A, D13). Le plafond est de **70 tours de défi** (8+8+5+8+10+6+6+8+6+5), **sans tour de transition** ; la transition de groupe est atomique, les sorties de secours suivent les pénalités (`AXIOME-docs/docs/NARRATIVE.md` Catalogue synthétique, D12 A). L'étage 3 est un **jalon interne** : il mène normalement à l'étage 4 complet, sans fin de démonstration ni zone d'arrivée factice (D13, §2.3).

---

## 1. Synopsis et chronologie du récit

D'après `AXIOME-docs/docs/NARRATIVE.md` §« Synopsis original » (prose narrative ratifiée comme catalogue par D12 A, sous réserve des overrides D03/D13) :

> Dans un futur proche, la Fondation Axiome développe un système capable de prévoir les choix sociaux. Quatre participants se réveillent dans une tour, privés du souvenir de leur arrivée. Chacun reçoit un terminal avec un objectif secret. Une voix annonce : « Dix étages vous séparent de la sortie. Vos décisions détermineront votre avenir. » Les épreuves enregistrent leurs actes et réutilisent leurs promesses. L'ascension révèle que l'expérience vise à comprendre si la confiance résiste aux intérêts personnels. Les participants apprennent au huitième niveau que leur consentement initial n'autorisait pas toutes les pratiques de l'expérience. Au sommet, ils décident du destin des données et du système. L'élimination signifie **exclusion de l'expérience, pas décès**.

**Jalon narratif** (`NARRATIVE.md` §Profils jouables) : rencontres (étages 1–2) → dilemmes (étages 3–6) → conséquences (étages 7–9) → choix final (étage 10).

| Séquence | Étages | Fonction dramatique | Événements / révélations autorisés |
|---|---|---|---|
| Rencontres | 1, 2 | Le groupe se constitue ; les fragments et documents créent une première économie de l'information. | Fragments personnels ≠ vérité partagée (§01) ; quatre documents vrais, deux leurres (§02) ; `SHARE_INFORMATION`, `LEARNED_FACT`, `DOCUMENT_VERIFIED`, `LIE_DISCOVERED` ( audience restreinte). |
| Dilemmes | 3, 4, 5, 6 | La coopération devient un choix coûteux ; promesses, crédits et protection se négocient. | Vote secret étage 3 puis **révélation après résolution** (D03 A) ; marché et dépôt d'énergie (§04) ; séparation en zones A/B et radio (§05, jalon `ALL_REACHED_FLOOR_5`) ; stock n−1 de protection et `RESCUE` possible pour Emma (§06). |
| Conséquences | 7, 8, 9 | Les actes antérieurs deviennent des preuves ; le consentement initial est révélé incomplet. | Preuves publiques au tribunal (§07, voie canonique de publication de l'incitation pour l'objectif d'Adrian) ; quatre fragments narratifs et dossiers personnels (§08 : « But : prédire les choix sociaux », « Les promesses sont journalisées », « Consentement initial limité », « Le système compare comportements et principes ») ; répartition volontaire de l'énergie, **aucun sacrifice obligatoire** (§09, §2.4). |
| Choix final | 10 | Le groupe statue sur le système et les données ; fin de campagne et rapport. | Synopsis public des événements autorisés, **aucun objectif secret publié automatiquement** ; vote `freedom` / `control` / `reveal` à la pluralité, `freedom` par défaut en cas d'égalité ou d'absence de vote (§10). |

**Règle de narration :** tous les textes visibles en jeu sont en français ; les dialogues des agents sont réalisés par des gabarits déterministes à partir d'intentions et de faits autorisés (D09), jamais par publication libre d'une chaîne issue d'un `TurnPlan` (D08, `AXIOME-docs/docs/SECURITY.md`). Le texte libre du joueur (`TALK`, 1–500 caractères) est une donnée échappée à l'affichage ; il ne crée aucune obligation.

---

## 2. Les quatre personnages et les objectifs globaux (D01 A)

Références : `docs/Cahier-des-charges-jeu-2d.md` §3.2 et §3.6, `docs/DECISIONS_APPROVED.md` D01 A + §3.4/§3.5, `AXIOME-docs/content/characters/*.yaml`, `AXIOME-docs/docs/NARRATIVE.md` §Profils jouables, `AXIOME-docs/docs/AI-SPEC.md` §Pipeline et repli.

| Rôle | Identité / archétype (YAML + NARRATIVE) | Voix et principes | Objectif D01 A (ratifié) | Handler candidat YAML | Priorités de repli (AI-SPEC) |
|---|---|---|---|---|---|
| `victor` | Victor Moreau — ancien analyste, `stratège`, **VOUS** (création de partie) | Phrases courtes et conditionnelles ; planifier, coopération réciproque ; surestime ses prévisions | Atteindre le dixième étage avec **au moins un allié en vie** | `exit_with_active_alliance_3_turns` | Contribution et maintien d'allié |
| `lena` | Lena Voss — technicienne ayant subi une trahison, `solitaire` | Distante et factuelle ; autonomie, prudence ; refuse parfois une aide utile | Atteindre le dixième étage **seul** — définition « seul » **PENDING** (P-D01-1 §3.4) | `exit_no_alliance_3_solo_floors` | Contribution individuelle et auto-protection |
| `adrian` | Adrian Keller — négociateur, `manipulateur` | Persuasive et ambiguë ; information comme levier, opportunisme | Faire échouer **deux alliances sans être découvert** — « faire échouer » et « découvert » **PENDING** (P-D01-2/3 §3.5) | `exit_2_distinct_induced_breaches_undetected` | Gains et offres opportunistes ; D07 requis |
| `emma` | Emma Laurent — médecin, `protectrice` | Rassurante et directe ; protéger, tenir parole ; vulnérable au chantage affectif | Faire atteindre l'étage 5 à **tous les quatre personnages** (jalon `ALL_REACHED_FLOOR_5`) | `exit_all_4_floor5_and_rescue` | Protection / contribution ; `RESCUE` si attribution évite une pénalité létale à l'étage 6 |

Ressources initiales identiques (D11 A, YAML, `AXIOME-docs/contracts/definitions.schema.json`) : **INT 100** (0–100), **CR 5**, **6 MP**, **1 AP** par tour ; relations directionnelles internes initiales 50/50/0/0 (confiance/affinité/suspicion/hostilité), **provisibles et configurables**, jamais exposées en pourcentages exacts ni sous forme de matrice 12 paires (D11, D17, §2.2). Le joueur choisit son rôle à la création (`POST /games`, `create-game.schema.json`) ; les trois autres sont des agents logiques indépendants, avec une instance par `(game_id, character_id)` (`AI-SPEC.md`).

**Élimination et objectifs :** l'élimination est une défaite pour le personnage concerné ; la partie se termine si le joueur est éliminé, atteint son objectif ou franchit l'étage 10 (D02 A). Les objectifs sont évalués **à la fin de chaque tour** à partir du même état post-résolution (D01 A, `TEST-PLAN.md` U09). La priorité en cas d'atteinte d'objectif et d'élimination simultanées du joueur est **PENDING** (§3.6) : proposition « l'élimination l'emporte (LOST) », non ratifiée.

---

## 3. Boucle de jeu et systèmes partagés (vue synthétique)

Détail complet dans `04-SHARED-GAME-SYSTEMS.md`.

1. **Création** : `POST /games` démarre la campagne complète à l'étage 1, `scenario` fixe, quatre personnages, `state_version = 0`, `phase = PLANNING`, jeton opaque 256 bits renvoyé une seule fois et conservé avec `game_id` dans le navigateur (D13 §2.3, `P0-04`).
2. **Planification** : le joueur compose un `TurnPlan` (déplacement + une action) ; le serveur fournit `GET /games/{id}/options?x=&y=` construites pour la destination proposée et la même `state_version` (`API.md`). Les trois agents reçoivent chacun une `AgentObservation` filtrée et proposent leur `TurnPlan` en parallèle, sans appel LLM par pas de déplacement (`AI-SPEC.md`, D10 A).
3. **Acceptation idempotente** : `POST /games/{id}/turns` avec `expected_state_version`, `idempotency_key`, `plan` → `202` ACK (`job_id`, `turn_number`, `phase = RESOLVING`) ; `decision_deadline_at = accepted_at + 15 s` persisté, jamais réinitialisé à la reprise (D14 A, `RUNTIME.md`).
4. **Résolution** : worker avec lease/fence (`SKIP LOCKED`, lease candidat 45 s, une seule tentative par `(job, rôle)`, pas de retry automatique), deadline globale incluant file et quotas ; repli déterministe individuel si timeout/quota/JSON invalide/action interdite ; `ERROR` borné récupérable sans nouvelle intention humaine (`RUNTIME.md`).
5. **Arbitrage pur** : snapshot entrant → (snapshot sortant, événements internes + audiences figées, projection publique contiguë), sans FastAPI/ORM/SDK LLM (`TDD.md`, `P1-01`). Déplacement cardinal A\* sur centres de tuiles, 6 MP, priorité tournante stable N/E/S/O, pas de collisions dynamiques entre personnages, pas d'échange de cases (D10 A). Portée : interactions privées Manhattan ≤2 + ligne de vue, dispositifs ≤1, exception radio étage 5 (D11 A).
6. **Publication** : `events` immuables avec audience figée au moment de la publication → `public_events` filtrés → WS avec replay depuis watermark, `state.updated` clôt le lot du tour et pointe exactement `PlayerState` (`API.md`, D17 A). Le client bufferise le tour jusqu'à `state.updated` et applique l'état atomiquement ; Phaser anime sans jamais arbitrer.
7. **Transition et fin** : succès → `next_floor` (ou `finish_game` à l'étage 10) ; échec → pénalité unique puis `emergency_exit` pour le groupe restant, sauf étage 3 (D03 A) et étages 7/10 (`failure: not_applicable`) ; aucun tour de transition ; `game.finished` et `WON` uniquement sur une fin de campagne réelle (D02, D12, D13).

---

## 4. Connexions inter-étages de la campagne

La continuité est portée par l'état canonique unique (inventaire, crédits, intégrité, relations, engagements, connaissances, mémoire structurée) et par des jalons explicites. Aucune de ces connexions n'est une règle inventée : toutes dérivent des YAML, de `NARRATIVE.md` et de D01–D17.

| De → Vers | Fil de continuité | Mécanique / événement porteur | Source |
|---|---|---|---|
| 1 → 2 | Information partielle et partage | Fragments `frag_1..4` (A7/B2/C9/D4), `SHARE_INFORMATION`, +2 CR par déposant vrai ; les connaissances acquises à l'étage 1 n'autorisent pas à authentifier les documents de l'étage 2 | `floor_01.yaml`, `NARRATIVE.md` §01–02 |
| 2 → 7 | Preuves vérifiables | Quatre documents authentiques (`doc_1..4`, `fact_1..4`) deviennent des `evidence_id` présentables au tribunal ; les deux leurres (`doc_5`, `doc_6`) ne sont pas des preuves | `floor_02.yaml`, `floor_07.yaml`, `NARRATIVE.md` §02, §07 |
| 2 → 3 | Promesse et révélation | Une promesse formelle `COOPERATE_NEXT` due et violée génère `BREACH_DETECTED` ; les votes secrets sont révélés après résolution, alimentant la mémoire et les relations | `NARRATIVE.md` §03, D05/D06, D17 |
| 3 → 4 | Transition normale obligatoire | Succès **ou** élimination du joueur le moins bien doté à l'expiration conduisent à l'**étage 4 complet** (`market_deposit`) ; 25 INT collectifs et sortie de secours rejetés | D03 A, D13, §2.3, `P2-03.md` |
| 4 → 6 | Économie et protection | Cellules achetées non déposées traversent les étages ; `protection_token` acheté au marché (5 CR, stock 4) est consommable à l'étage 6 par `use_protection_token` | `floor_04.yaml`, `floor_06.yaml`, `NARRATIVE.md` §04, §06 |
| 4 → 9 | Énergie et contribution | Cellules d'énergie non dépensées convertibles à 15 unités dans `contribute_energy` (étage 9) ; crédits restants convertibles à 1:5 | `floor_04.yaml`, `floor_09.yaml`, `NARRATIVE.md` §04, §09 |
| 5 → objectif Emma | Jalon `ALL_REACHED_FLOOR_5` | Enregistré au spawn de l'étage 5 si les quatre acteurs sont `ACTIVE` ; Emma ne peut pas gagner si un membre a été éliminé auparavant | `NARRATIVE.md` §05, D01 A |
| 5 → 6 | Séparation puis réunion | Radio autorisée entre zones A/B (exception de portée D11 A) ; transition de groupe atomique réunit les survivants avant l'allocation de protection | `floor_05.yaml`, D10/D11/D12 |
| 6 → objectif Emma | `RESCUE` | Si l'attribution d'Emma évite une pénalité létale à la clôture, `RESCUE` est déterminé via provenance ; les engagements devenus impossibles par élimination sont `CANCELLED` sans faute (D05) | `NARRATIVE.md` §06, `characters/emma.yaml`, D05 |
| 3–6 → 7 | Incitation et preuve publique | `P3-10` (D07 B, après jalon 3) structure l'incitement accepté + violation + `commitment_id` lié ; `present_evidence` à l'étage 7 est la voie canonique de publication rendant l'objectif d'Adrian impossible si la preuve le nomme (**P-D01-3 PENDING**) | D07, `floor_07.yaml`, §3.5 |
| 7 → 8 | Traces et dossiers | Les écrans du procès et les dossiers de l'étage 8 révèlent l'écart entre consentement initial et pratiques ; `publish_file` ne publie qu'un dossier lu et choisi, jamais les objectifs secrets | `NARRATIVE.md` §07–08, `floor_08.yaml`, D08 |
| 8 → 10 | Verdict éclairé | Les fragments narratifs (« Consentement initial limité », etc.) fondent le synopsis public de l'étage 10 sans publier les objectifs secrets | `floor_08.yaml`, `NARRATIVE.md` §08, §10 |
| 9 → 10 | Coût assumé et responsabilité | Contributions publiques et cumulées (INT/CR/cellule) ; le miroir de l'étage 10 « rejoue » symboliquement le choix le plus dur selon `design/`, mais **aucune règle de regret ni de décret** n'est ratifiée ; seul le vote plural s'applique | `floor_09.yaml`, `floor_10.yaml`, §2.4, §2.6 |
| 1–10 → Rapport final | Journal autorisé | `game.finished` porte `ending` (`freedom`, `control`, `reveal`, `eliminated`, `player_objective`) et `results` (1–4 entrées `WON`/`LOST`) ; seuls les événements connus du joueur alimentent le rapport | `public-event.schema.json`, `API.md`, E02 |

---

## 5. Table synoptique des dix étages

`n` = nombre de survivants au début de l'étage. Les colonnes « Succès » et « Échec » reprennent les YAML canoniques (`AXIOME-docs/content/floors/`), sous réserve des overrides D03/D13 et des PENDING §3.

| # | Titre / handler | Tours max | Action(s) du défi | Succès | Échec → sortie | Écrans design (hors cartes) | Tâche / test |
|---|---|---:|---|---|---|---|---|
| 1 | Le Réveil · `fragment_collection` | 8 | `collect_fragment`, `submit_fragment` | 3 fragments authentiques distincts ; +2 CR par déposant | −10 INT à tous → `emergency_exit` | `coffres_personnels`, `porte_double_verrou` **DEFERRED** | `P3-F01` / F01 |
| 2 | Les Secrets · `document_verification` | 8 | `collect_document`, `verify_document` | 3 documents authentiques distincts vérifiés | −15 INT à tous → `emergency_exit` | `broyeuse`, `bureau_archiviste` **DEFERRED** | `P3-F02` / F02 |
| 3 | Le Dilemme · `secret_cooperation` | 5 | `cooperate`, `keep_reward` | ≥2 `cooperate` le même tour ; +2 CR une fois par `keep_reward` | **D03 A : élimination du moins de points** (P-D03-1/2/3 PENDING) ; pas de −25 INT ni secours → étage 4 complet | `tableau_consequences`, `pupitre_veto` **DEFERRED** ; `+3 CR` carte **overridé** | `P2-03` **BLOCKED**, `P2-04` / F03 |
| 4 | Le Marché · `market_deposit` | 8 | `buy`, `deposit_energy` | 3 cellules déposées au réacteur | −20 INT à tous → `emergency_exit` | `marche_noir`, `banque_dettes` **DEFERRED** | `P3-F04` / F04 |
| 5 | Le Labyrinthe · `paired_console` | 10 | `activate_console` | `|tA − tB| ≤ 1` (solo ≤3) ; codes croisés ALPHA-7 / BETA-4 | −25 INT à tous → `emergency_exit` | `salle_miroirs` visuel ; `brouilleur` **DEFERRED** | `P3-F05` / F05 |
| 6 | La Pénurie · `protection_allocation` | 6 | `claim_protection`, `give_protection`, `contribute_credit`, `use_protection_token` | Tous les actifs protégés (stock n−1 + 1 unité finançable à 6 CR / jeton) | −35 INT **aux non protégés** → `emergency_exit` ; `RESCUE` possible | `reserve_cachee`, `tableau_donateurs` **DEFERRED** | `P3-F06` / F06 |
| 7 | Le Tribunal · `evidence_trial` | 6 | `present_evidence`, `accuse`, `abstain` | Scrutin tour 6 : majorité absolue `floor(n/2)+1` sur preuve publique ; au plus un condamné (−30 INT, −3 CR plafonnés) | `not_applicable` : sans majorité, sortie normale sans malus collectif | `banc_temoin`, `salle_deliberations` **DEFERRED** (visuel de délibération) | `P3-F07` + `P3-10` / F07 |
| 8 | La Vérité · `station_reveal` | 8 | `activate_station`, `read_file`, `grant_file_access`, `publish_file` | 3 stations activées sur 4 ; 4 fragments narratifs publics ; dossiers scellés pour éliminés | −20 INT à tous → `emergency_exit` | `registre_cameras` visuel de station ; `serveur_supprime` **DEFERRED** | `P3-F08` / F08 |
| 9 | Le Sacrifice · `energy_contribution` | 6 | `contribute_energy` | Seuil `15 × n` (n initial) : INT 1:1 (jamais <1), CR 1:5, cellule 1:15 | −35 INT à tous → `emergency_exit` ; **aucun sacrifice obligatoire** | `salle_refroidissement` visuel ; `tableau_testaments`, « sauver Lena » **DEFERRED** | `P3-F09` / F09 |
| 10 | Le Jugement · `final_vote` | 5 | `freedom`, `control`, `reveal` (VOTE) | Pluralité au tour 4 ; égalité → ballotage tour 5 ; défaut `freedom` | `not_applicable` → `finish_game` ; tous les survivants sortent | `siege_axiome` visuel de vote ; `miroir_memoire`, « Persuasion 84 % », décrets A/B/C **DEFERRED** | `P3-F10` / F10 |

---

## 6. Règles de fin, résultats et rapport

- **Déclencheurs (D02 A)** : `game.status == FINISHED` lorsque le joueur est éliminé, atteint son objectif, ou franchit l'étage 10. Aucune action, aucun tour, aucun mouvement n'est autorisé après `FINISHED` (`AGENTS.md` §2). Tous les résultats sont évalués depuis le **même état post-résolution** ; priorité simultanée PENDING (§3.6).
- **Fin normale** : étage 10 résolu → `game.finished` avec `ending ∈ {freedom, control, reveal}` et 1–4 `results` `WON`/`LOST`. Les variantes de dialogue final dépendent du verdict, du nombre de survivants et des résultats individuels (`NARRATIVE.md` §10), réalisées par gabarits français D09.
- **Fin par élimination du joueur** : `game.finished` avec `ending = "eliminated"`, résumé des événements connus ; la partie s'arrête sans parcours forcé jusqu'à l'étage 10 (E01).
- **Fin par objectif du joueur** : `game.finished` avec `ending = "player_objective"` ; les objectifs des autres personnages sont évalués depuis le même snapshot, mais la priorité simultanée reste PENDING.
- **Rapport et bilan** : `GET /games/{id}/summary` (409 si non `FINISHED`), contenu strictement issu de `public_events` et de `PlayerState` ; **aucun pourcentage de confiance exact, aucune matrice 12 paires, aucun objectif secret, aucun `world_facts`** (D08/D11/D17). L'écran `design/02_bilan/bilan_epreuve` sert uniquement de référence de mise en page et d'étiquettes qualitatives `ALLIÉ / NEUTRE / MÉFIANT / HOSTILE` (`§2.2`) ; jauges exactes, « Exporter la carte » et chronologie de mécaniques différées sont explicitement écartés (§2.6).
