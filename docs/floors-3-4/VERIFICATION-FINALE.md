# AXIOME — Vérification finale ciblée étages 3–4 (aucun code modifié pour cette vérification)

## 1. Personnages et assets originaux

**Originaux retrouvés pour les 4 personnages** (aucun design créé) :

| Catégorie | Chemin original | Forme réelle |
|---|---|---|
| Marche | `design/03_personnages/marche/{victor,lena,adrian,emma}/index.html` | 18 PNG en data-URI base64 dans le HTML |
| Actions | `design/03_personnages/actions/{...}/index.html` | 26 PNG base64 |
| Portraits | `design/03_personnages/portraits/{...}/index.html` | 8 PNG base64 |
| Réactions | `design/03_personnages/reactions/{...}/index.html` | 32 PNG base64 |
| Fiche HD-2D (canonique, D§2.5) | `design/03_personnages/fiche_personnages/images/image_1..3.png` | fichiers PNG séparés |
| Planche | `design/03_personnages/planche_personnages/images/image_1..3.png` | fichiers PNG séparés |
| Intégration moteur | `design/03_personnages/integration_moteur/index.html` | spécification sprites 48×48, ancrage (24,46) |

Les `source.txt` des 16 planches déclarent `assets: []` : les PNG y sont
encastrés en base64, aucun fichier image séparé n'existe.

**Réutilisation réelle dans les étages 3–4** (copies locales, SHA-256 identiques aux originaux) :

| Copie utilisée | Original | Usage |
|---|---|---|
| `frontend/public/design/floor-03-map.png` (`3b9cbf2d…`) | `design/01_etages/etage_03_le_dilemme/map/images/image_1.png` | `Floor3Panel.tsx:21` (scène) |
| `frontend/public/design/floor-04-map.png` (`d3934c92…`) | `design/01_etages/etage_04_le_marche/map/images/image_1.png` | `Floor4Panel.tsx:20` (scène) |
| `frontend/public/design/floor-03-tableau.png` (`d6d5f45e…`) | `design/01_etages/etage_03_le_dilemme/challenges/tableau_consequences/images/image_1.png` | **copié mais non référencé dans le code** |

**Personnages non intégrés visuellement : les 4** (Victor, Lena, Adrian, Emma).
Aucun portrait/sprite n'est affiché dans les panneaux 3–4 (panneau de groupe
textuel uniquement). Ils ne sont pas introuvables : leur intégration exige
l'extraction des base64 et la production de feuilles game-ready (tâche
officielle `P2-02`, WAITING).

## 2. Vérification fonctionnelle après redémarrage complet

Scénario rejoué via l'API réelle (backend redémarré, PostgreSQL 17 `docker compose`) :

- `health 200`, création `201`, **floor4 avant floor3 → 422**, choix invalide → 422,
  session inconnue → 404.
- Étage 3 tour 1 : `success`, votes révélés `{victor: cooperate, lena: keep_reward,
  adrian: keep_reward, emma: cooperate}` (Lena/Adrian +2 CR), Victor reste à 5 CR (coopéré).
- Étage 4 : `ongoing (deposited 0)` → `success (deposited 3)`, `floor5_handoff.next_floor = 5`.
- **Persistance PostgreSQL** : ligne `games` de la session en `phase=FINISHED, state_version=3`,
  `floor4_finished=true` ; après **redémarrage du backend**, le payload reste chargeable
  (`global_turn=3`, 12 événements) via `PostgresRepository.load`.
- **Limite prouvée** : après redémarrage, `GET /games/{id}` retourne **404** —
  la session persistée n'est pas réhydratée en objet jouable (`service.py: get()`),
  la mémoire d'agents (RAM) n'est pas restaurée. Réhydratation = Phase 1 (`P1-04`), non implémentée.
- Tests : backend **19 passed** (dont roundtrip PG17 réel), frontend lint propre,
  **4 vitest passed**, build OK. Mémoire/ressources des agents vérifiées en cours de
  session par les tests (promesses tenues/rompues, crédits, cellules, inventaire).

## 3. État réel d'intégration

**Entièrement développé et testé**
- Handlers purs étages 3–4 (règles officielles YAML + alternatifs DEFERRED documentés),
  agents déterministes, service de campagne 3→4, API REST + WebSocket, persistance
  PostgreSQL 17 (table `games` officielle), UI 3–4 fonctionnelle et vérifiée en Chrome,
  transitions 3→4 et handoff 4→5 (contrat dict).

**Développé avec adaptateurs locaux**
- Entrée étage 2 : adaptateur `previous_floor_result` (dict) en attendant le vrai floor 2.
- Handoff étage 5 : dict produit, aucun consommateur réel encore.
- Persistance : snapshot `games` de branche (`engine_version=floors34-slice-1`) ;
  `turn_jobs`/`events` officiels non alimentés ; session non réhydratée après restart.
- Agents : politiques déterministes locales derrière `AgentPolicy`, pas le pilote LLM.

**Attend les étages 2 et 5 des coéquipiers**
- Branchement réel des contrats d'entrée/sortie voisins (remplacement des adaptateurs dict),
  propagation des preuves/inventaires inter-étages de bout en bout.

**Dépend encore du moteur global AXIOME (Phase 1, WAITING)**
- Moteur pur P1-01, files/lease/reprise P1-04, perception/audiences P1-07, client Phaser
  P1-08/P1-09, cartes Tiled et sprites game-ready P2-01/P2-02, ratification PENDING
  (P2-03 `BLOCKED`), pilote LLM P1-05/P1-06.

## 4. Git
Aucun commit, push, merge ni changement de branche (toujours `etage-3-4`) ;
`git status` : seuls les fichiers de la branche + `frontend/index.html` modifié
et le PDF préexistant non suivi.
