# Mission complémentaire — portraits originaux + restauration de session

## 1. Assets personnages extraits (originaux inchangés)

Source : PNG base64 encastrés dans
`design/03_personnages/portraits/{victor,lena,adrian,emma}/index.html`
(8 expressions 128×128 par personnage : NEUTRE, SOURIANT, EN COLÈRE, EFFRAYÉ,
MÉFIANT, TRISTE, TRAHISON, RÉSIGNÉ). Extraction byte-exacte par
`docs/floors-3-4/extract_character_portraits.py` (décodage base64, aucune
modification d'image). Seul le portrait NEUTRE de chaque personnage est copié
dans le client (les 32 planches ne sont pas chargées) :

- `frontend/public/design/characters/victor-neutre.png` (23963 o, sha256 `5b43758d5bfe…`)
- `frontend/public/design/characters/lena-neutre.png` (24579 o, `3b01ad848c30…`)
- `frontend/public/design/characters/adrian-neutre.png` (22578 o, `c1ce47b3ad05…`)
- `frontend/public/design/characters/emma-neutre.png` (26730 o, `86999a1865e9…`)

Intégration : portrait de chaque membre dans le panneau « ÉTAT DU GROUPE »
(`Hud.tsx`, les deux étages) et dans la révélation des votes (`Floor3Panel`).
Association vérifiée visuellement contre les originaux (Victor lunettes/veste
ambre, Lena vert, Adrian costume/cravate rouge, Emma voile ivoire).
Les poses marche/actions/réactions restent non intégrées : ce sont des
planches d'animation pour le moteur Phaser (P1-08/P2-02), pas des portraits d'UI.

## 2. Restauration après redémarrage (compatible P1-04)

Étudié : `docs/phases/phase-1/P1-04.md` (WAITING) et
`AXIOME-docs/contracts/snapshot.schema.json`. Solution retenue, sans nouveau
moteur ni nouvelle table : le payload de branche (`payload_version: 2`,
dans le snapshot `games` officiel) sérialise désormais l'état complet —
personnages (ressources + relations internes), mémoires d'agents, états des
handlers 3/4 (tours, votes, stocks, engagements), événements, handoff.
`CampaignService.get()` réhydrate depuis PostgreSQL quand la session n'est
pas en cache ; REST et WebSocket partagent le même objet restauré.
Le lease/fence/idempotence de P1-04 restent à brancher par-dessus ce seam.

**Test réel** : session créée via API (PostgreSQL), étage 3 terminé, backend
tué et relancé → `GET /games/{id}` = **200** (`floor3.finished=True`),
reprise de l'étage 4 jusqu'à `success`, ligne PostgreSQL `FINISHED`.
Anciens payloads (format pré-v2) : rejet explicite, nouvelle partie requise.

## 3. Captures Chrome avant/après

- **Avant** (session précédente) : panneau de groupe textuel seul, aucun visage.
- **Après** : étage 3 et étage 4 montrent les 4 portraits originaux à côté de
  chaque membre (captures prises dans Chrome, parcours cliqué jusqu'à l'étage 4).

## 4. Tests

- Backend : **21 passed, 1 skipped** sans DSN ; **1 passed** le test PostgreSQL
  avec `AXIOME_TEST_PG_DSN` (roundtrip sur le schéma officiel).
- Nouveaux tests de restauration : `backend/tests/challenges_floors/test_restore.py`.
- Frontend : lint propre, **4 vitest passed**, build OK.

## 5. Dépendances restantes

- Sprites animés/poses : `P1-08` (Phaser) + `P2-02` (feuilles game-ready).
- Lease/fence, file de tours, idempotence : `P1-04` (le seam de restauration
  ci-dessus est le point de branchement prévu).
- Ratification PENDING P-D03 (`P2-03` BLOCKED) et pilote LLM (`P1-05/P1-06`) inchangés.
