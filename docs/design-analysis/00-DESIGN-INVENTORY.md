# AXIOME — Inventaire des sources de conception et méthodologie d'analyse

**Objet :** recenser l'intégralité des sources examinées pour produire la spécification fonctionnelle française des dix étages, établir l'ordre d'autorité, la méthode de lecture et les limites d'inspection, afin que chaque règle décrite soit traçable et qu'aucune règle, intrigue ou comportement ne soit inventé.

**Date d'analyse :** 2026-12-25. **Périmètre :** analyse documentaire en lecture seule ; aucun code produit, aucun fichier normatif ou `design/` modifié.

---

## 1. Ordre d'autorité appliqué

Conformément à `AGENTS.md` §1, `docs/phases/README.md` ligne 3 et `docs/DECISIONS_APPROVED.md` ligne 5 :

1. `docs/Cahier-des-charges-jeu-2d.md` (**CDC**) — autorité normative suprême (dix étages, objectifs, règles, critères d'acceptation).
2. `docs/DECISIONS_APPROVED.md` — décisions ratifiées **D01–D17**, règles dérivées (§2 : tableau de trahison, impressions qualitatives, absence de fin de démo, priorité du plan sur le design sur les conflits numériques, identité visuelle HD-2D, mécaniques différées, lacunes C02–C06) et propositions **PENDING** non approuvées (§3).
3. `AXIOME-docs/` — plan révision 1.1 : `docs/` (GDD, NARRATIVE, TDD, API, AI-SPEC, SECURITY, DATABASE, CONVENTIONS, RUNTIME, TEST-PLAN, MVP, ANNEXES, ROADMAP), `content/floors/floor_01.yaml`–`floor_10.yaml`, `content/characters/*.yaml`, `contracts/*.schema.json`, `validate_docs.py`. En cas de conflit numérique entre le plan et `design/`, **le plan l'emporte** (`docs/DECISIONS_APPROVED.md` §2.4). Les documents GDD/NARRATIVE restent candidats et subordonnés aux décisions ratifiées (`AXIOME-docs/docs/CONVENTIONS.md` §Sources d'autorité).
4. `design/` — référence **visuelle et fonctionnelle uniquement**, sans pouvoir créateur de règle. Les 54 écrans sont tous `A_VERIFIER` (`design/README.md` §Vérification) : aucun aperçu complet `preview.png` n'existe, ce qui interdit de déclarer un écran visuellement validé.

Règle d'arbitrage complémentaire : `docs/phases/README.md` fournit la table de traitement de chaque écran (`COVERED`, `DEFERRED`, `PARTIAL`) et l'affectation des tâches ; elle sert de base à la répartition parallèle, sans créer de règle de jeu.

---

## 2. Inventaire des sources normatives et de conception

| Famille | Fichiers / chemins | Rôle dans l'analyse |
|---|---|---|
| CDC | `docs/Cahier-des-charges-jeu-2d.md` (231 lignes, §1–§9) | Contexte, quatre personnages, dix étages, exemple §3.5, objectifs §3.6, exigences §4, architecture §5, critères §9. |
| Décisions | `docs/DECISIONS_APPROVED.md` (183 lignes, D01–D17, §2.1–2.7, §3.1–3.7, §4) | Source contraignante d'interprétation, override, périmètre final 10 étages, PENDING et tâches `BLOCKED`. |
| Règles de contribution | `AGENTS.md`, `CLAUDE.md`, `docs/phases/README.md` (46 tâches, graphe, propriété exclusive des fichiers, couverture 54/54 écrans) | Organisation en phases, propriété disjointe, statuts `DONE`/`READY`/`WAITING`/`BLOCKED`, contraintes CI. |
| Récit et catalogue | `AXIOME-docs/docs/NARRATIVE.md` (67 lignes, synopsis, profils, catalogue, §01–§10) | Chronologie narrative, décors, phrases d'ambiance, actions, variantes solo, jalons et sorties de secours. **Catalogue candidat**, ratifié par D12 A sous réserve des overrides D03/D13. |
| Mécanique et architecture | `AXIOME-docs/docs/GDD.md`, `TDD.md`, `CONVENTIONS.md`, `API.md`, `RUNTIME.md`, `DATABASE.md`, `AI-SPEC.md`, `SECURITY.md`, `MVP.md`, `TEST-PLAN.md`, `ANNEXES.md`, `ROADMAP.md` | Boucle de tour, catalogue d'actions, contrat Tiled 32 px, transaction et fencing, audiences, agents/mémoire/repli, tests U/A/I/E/F et M01–M12, jalons conditionnels. |
| Configuration canonique | `AXIOME-docs/content/floors/floor_01.yaml` … `floor_10.yaml` ; `AXIOME-docs/content/characters/{victor,lena,adrian,emma}.yaml` | Handlers, actions, paramètres, seuils, stocks, récompenses, pénalités, transitions, objectifs et profils (`decision_status: PENDING` jusqu'à alignement `P0-07`). |
| Contrats réseau | `AXIOME-docs/contracts/*.schema.json` et `*.example.json` (25+ fichiers, dont `definitions.schema.json`, `floor-config.schema.json`, `handler-settings.schema.json`, `handler-state.schema.json`, `snapshot.schema.json`, `player-state.schema.json`, `turn-plan.schema.json`, `public-event.schema.json`, `agent-observation.schema.json`) | Formats figés de la révision 1.1 ; objets fermés, audiences, projections publiques, options et événements. |
| Tâches détaillées | `docs/phases/phase-0/*.md` … `phase-4/*.md` (46 fiches) | Allowed files, contrats consommés/produits, mocks temporaires, critères d'acceptation et tests par tâche. |
| Exports Stitch | `design/README.md`, `design/_tools/inventory.json`, `design/_tools/verification.json`, 54 dossiers `index.html` + `source.txt` + `images/*.png`, 4 ZIP + 1 MD annexes | Référence visuelle/HUD/décor, identité des personnages, ambiance des écrans ; **aucune règle**. |

---

## 3. Inventaire des 54 écrans `design/`

Répartition issue de `design/README.md` et vérifiée contre `docs/phases/README.md` §« All 54 design screens » : **50 écrans classés principaux + 2 versions d'archive + 2 prototypes anglais non classés = 54**.

### 3.1 Cartes d'étage (10 écrans)

| Étage | Chemin `design/01_etages/.../map/index.html` | Traitement (`docs/phases/README.md`) |
|---|---|---|
| 1 | `etage_01_le_reveil/map` | COVERED — P3-F01 |
| 2 | `etage_02_les_secrets/map` | COVERED — P3-F02 |
| 3 | `etage_03_le_dilemme/map` | COVERED — P2-01 |
| 4 | `etage_04_le_marche/map` | COVERED — P3-F04 |
| 5 | `etage_05_le_labyrinthe/map` | COVERED — P3-F05 |
| 6 | `etage_06_la_penurie/map` | COVERED — P3-F06 |
| 7 | `etage_07_le_tribunal/map` | COVERED — P3-F07 |
| 8 | `etage_08_la_verite/map` | COVERED — P3-F08 |
| 9 | `etage_09_le_sacrifice/map` | COVERED — P3-F09 |
| 10 | `etage_10_le_jugement/map` | COVERED — P3-F10 |

### 3.2 Écrans de défi (20 écrans : 2 par étage)

| Étage | Écran 1 | Écran 2 | Traitement |
|---|---|---|---|
| 1 | `coffres_personnels` (DEFERRED) | `porte_double_verrou` (DEFERRED) | Aucune règle ; décor uniquement |
| 2 | `broyeuse` (DEFERRED) | `bureau_archiviste` (DEFERRED) | Aucune règle ; décor uniquement |
| 3 | `tableau_consequences` (DEFERRED : 35/62/88 %, effacement craie) | `pupitre_veto` (DEFERRED : jeton veto) | Aucune règle ; décor uniquement |
| 4 | `marche_noir` (DEFERRED : objets ciblés) | `banque_dettes` (DEFERRED : prêt 3 CR +1) | Aucune règle ; décor uniquement |
| 5 | `salle_miroirs` (COVERED comme visuel de salle `paired_console`, fenêtre 1 tour ; rotation des miroirs non réglée) | `brouilleur` (DEFERRED : coupure radio 2 tours) | Décor / ambiance uniquement |
| 6 | `reserve_cachee` (DEFERRED : sceau secret) | `tableau_donateurs` (DEFERRED : ration partagée) | Aucune règle ; décor uniquement |
| 7 | `banc_temoin` (DEFERRED : marteau/témoins/un mensonge) | `salle_deliberations` (DEFERRED pour la règle « pacte » ; visuel de délibération privée) | Décor / ambiance uniquement |
| 8 | `registre_cameras` (COVERED comme visuel de station ; révélation d'images archivées DEFERRED) | `serveur_supprime` (DEFERRED : câbles 1→2→3, dossier caché) | Décor / ambiance uniquement |
| 9 | `salle_refroidissement` (COVERED comme visuel de salle `energy_contribution` ; « Tour sacrifié pour sauver Lena » DEFERRED) | `tableau_testaments` (DEFERRED : sceaux/testaments) | Décor / ambiance uniquement |
| 10 | `miroir_memoire` (DEFERRED : « Referais-tu ce choix ? ») | `siege_axiome` (COVERED comme visuel de vote plural ; « Persuasion 84 % » et décrets A/B/C DEFERRED) | Décor / ambiance uniquement |

La liste exhaustive des dérogations est normalisée dans `docs/DECISIONS_APPROVED.md` §2.6.

### 3.3 Bilan, personnages, archives et non classés (24 écrans)

| Groupe | Chemins | Détail / traitement |
|---|---|---|
| Bilan (1) | `design/02_bilan/bilan_epreuve` | PARTIAL — P1-09 + P4-01 : impressions qualitatives et rapport autorisé ; **jauges exactes 96/92/64/98 %, « Exporter la carte », chronologie de mécaniques différées DEFERRED** (D11/D17). |
| Planches et fiches (3) | `03_personnages/planche_personnages`, `03_personnages/fiche_personnages`, `03_personnages/fiche_personnages/_anciennes_versions/20261221_2059` | `fiche_personnages` = **identité canonique HD-2D** (P2-02) ; `planche_personnages` = référence visuelle ; ancienne version = archival DEFERRED. |
| Intégration moteur (1) | `03_personnages/integration_moteur` | COVERED (P1-08 + P1-09 + P2-02) avec incompatibilités enregistrées : tuiles 32×32, sprites 48×48, ancrage (24, 46), boîte 20×12 **présentation seule**, `SPAWN_05_RES_A`/`06_RES_B` **supprimés** (slots 0–3 seulement), contours = impressions uniquement (`docs/DECISIONS_APPROVED.md` §2.5). |
| Feuilles par personnage (16) | `03_personnages/{marche,actions,portraits,reactions}/{victor,lena,adrian,emma}` | 4×4 marche 4 directions non miroitées, 6 cycles d'action ×4 images, 8 expressions de portrait 128×128, 6 réactions ×4 + atlas d'émotes 16×16. Référence de gestuelle et de palette ; `portraits/*` rattachés à P1-09, les autres à P2-02. |
| Archives (1) | `etage_03_le_dilemme/map/_anciennes_versions/20261221_2101` | Variante archivée « Étage 3 — Le Dilemme | La Tour aux Dix Étages », `+3 CR en secret`, `CR 5` initiaux ; DEFERRED. La principale conserve le titre « Étage 03 – Le Dilemme | AXIOME » (`design/README.md` §Versions : approbation à confirmer). |
| Non classés (2) | `_non_classe/classic_rpg_dialogue_interface`, `_non_classe/main_game_screen_floor_03` | Prototypes anglais « Ten-Story Spire / Astrolabe Lock » (Rowan, Vesper, Cairn, Lira), sans correspondance AXIOME ; DEFERRED, aucune règle ni texte à reprendre. |

### 3.4 Assets et état de vérification

- **153 PNG** recensés dans `design/` : 34 images de décor/écran à 1376×768 et 119 assets de personnages à 1024×1024 (planches de sprites, portraits, réactions). Aucun `preview.png` de capture d'écran complète ; les quatre ZIP annexes (`axion.zip`, `axion_2.zip`, `personne.zip`, `personne_2.zip`) ne contiennent pas non plus d'aperçu complet.
- **Tous les écrans sont `A_VERIFIER`** (`design/README.md` §Points d'attention) : le HTML et les assets ne constituent pas une validation visuelle.
- Les HTML d'exports chargent **Tailwind CDN et Google Fonts** : dépendances distantes interdites dans le client de jeu (CSP, `docs/DECISIONS_APPROVED.md` §2.5 point 5, `AXIOME-docs/docs/SECURITY.md` §Session et transport). Les assets doivent être extraits, vérifiés/licenciés et servis localement depuis `assets/public/`.

### 3.5 HUD commun observé sur les écrans d'étage

Éléments récurrents dans les `index.html` d'étage : `ÉTAGE NN / 10`, `TOUR x / y`, `DÉFI : <titre>`, `VOUS · VICTOR`, onglets `Fiche / Relations / Inventaire / Journal`, indicateur `Les agents réfléchissent…`, boîte de dialogue avec 2–3 lignes de choix, `PM`, `PA`, `CONFIRMER LE TOUR`, panneau `ÉTAT DU GROUPE` (4/4 actifs, CR, INT, impression), panneau `DÉFI` (objectif, boutons d'action et liens `[1]`/`[2]` vers les écrans de défi), `JOURNAL RÉCENT` (entrées `[T1]`, `[T2]`, …).

**Aucun écran ne documente d'état post-action** (pas de transition, pas d'écran de résultat intermédiaire, pas de variante selon le nombre de survivants, pas d'écran de fin de partie autre que `bilan_epreuve`). En conséquence, la spécification décrit l'état initial figé de chaque maquette et les états ultérieurs uniquement lorsqu'ils sont définis par les YAML et le moteur.

---

## 4. Méthodologie d'analyse

1. **Lecture normative ascendante** : CDC → D01–D17 et §2/§3 → `AXIOME-docs/` (NARRATIVE + YAML + schémas + TEST-PLAN) → `docs/phases/` → `design/`.
2. **Extraction textuelle des 54 `index.html`** : séparation du texte visible (titres, amphèmes AXIOME, libellés d'actions, choices de dialogue, entrées de journal, jauges affichées) des scripts/styles, afin d'identifier les écarts avec la configuration canonique.
3. **Cartographie par étage** : pour chaque étage, appariement 《 écrans design → handler YAML → règles approuvées → mécaniques différées → tâche Phase 3 → cas de test Fxx 》.
4. **Répartition en sections A–H** : Identité, Scénario chronologique, Mécaniques, Expérience écran par écran, Personnages IA, Backend, Frontend, Tests/acceptation.
5. **Collecte systématique des écarts** : toute incohérence numérique, chronologique, identitaire ou de vocabulaire est consignée dans `06-OPEN-QUESTIONS-AND-CONFLICTS.md` avec classification `BLOCKING` / `IMPORTANT` / `MINOR`, sans arbitrage inventé.
6. **Évaluation de maturité** : aucun étage n'est déclaré prêt tant qu'une question bloquante subsiste pour lui ou pour une dépendance normative de sa boucle (`07-FINAL-IMPLEMENTATION-READINESS.md`).

---

## 5. Limites de l'inspection et précautions d'usage

- **Aucune inspection visuelle des PNG** : ce modèle ne peut pas lire les images (erreur « this model does not support image input »). L'analyse des écrans repose sur `index.html`, `source.txt`, `design/README.md`, `_tools/inventory.json` et les dimensions/quantités de fichiers. L'aspect réel des décors, palettes, silhouettes et lisibilité des sprites reste à valider par un humain avant intégration artistique (`A_VERIFIER`).
- **Aucune lecture du contenu des 4 ZIP annexes** au-delà de leur Inventaire dans `design/README.md` ; ils ne sont pas une source de règles.
- **Aucune règle, intrigue ou réplique inventée** : les citations de dialogue présentes dans ce dossier sont soit des phrases d'amorces de `AXIOME-docs/docs/NARRATIVE.md`, soit des libellés textuels littéraux des maquettes Stitch, toujours identifiés comme tels et signalés `A_VERIFIER` / non normatifs. Les dialogues jouables produits par le jeu relèvent exclusivement des gabarits français déterministes de D09 (`P0-06`, `P2-06`).
- **Aucune validation d'implémentation** : aucun test (`pytest`, `vitest`, `validate_docs.py`, E2E) n'a été exécuté dans le cadre de cette analyse ; `AXIOME-docs/docs/MVP.md` §« État actuel » et `TEST-PLAN.md` confirment qu'aucun parcours M01–M12 ni test de jeu n'est encore réalisé.
- **PENDING non résolus** : les définitions de `docs/DECISIONS_APPROVED.md` §3 (P-D03-1/2/3, P-D01-1/2/3, priorité D02, D14/15/16) sont des propositions, pas des règles ; les tâches `P2-03`, `P2-08`, `P2-09`, `P4-08` restent `BLOCKED` et ne sont pas pré-implémentées.

---

## 6. Index des documents produits

| Document | Contenu |
|---|---|
| `00-DESIGN-INVENTORY.md` | Present inventaire, autorité, méthode et limites. |
| `01-CAMPAIGN-OVERVIEW.md` | Synopsis chronologique, connexions inter-étages, personnages/objectifs, système de tour, fin de campagne, table des dix étages. |
| `02-FLOORS-01-05.md` | Spécification A–H des étages 1 à 5. |
| `03-FLOORS-06-10.md` | Spécification A–H des étages 6 à 10. |
| `04-SHARED-GAME-SYSTEMS.md` | Systèmes transversaux : moteur, social, connaissances/audiences, dialogue, IA/mémoire, persistance, API/WS, frontend, tests. |
| `05-PARALLEL-DEVELOPMENT-PLAN.md` | Répartition 5 personnes par étage (M1–M5), responsables systèmes partagés, contrats et mocks, jalons d'intégration. |
| `06-OPEN-QUESTIONS-AND-CONFLICTS.md` | Tableau des manques et contradictions classés `BLOCKING`/`IMPORTANT`/`MINOR`, avec sources, impacts et décisions requises. |
| `07-FINAL-IMPLEMENTATION-READINESS.md` | Évaluation de maturité par étage et globale, portes de validation, actions du propriétaire/intégrateur. |
