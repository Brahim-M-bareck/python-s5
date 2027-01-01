# AXIOME — Rapport de livraison étages 3–4 (branche `etage-3-4`, aucun commit)

## Préclarification PostgreSQL appliquée

PostgreSQL 17 est la persistance principale : schéma officiel
`AXIOME-docs/database/schema.sql` appliqué tel quel sur le conteneur
`docker compose` (9 tables), migration de branche
`001_postgres_floors34.sql`, repository `postgres_repository.py` écrivant dans
la table `games` existante (snapshot JSONB conforme aux CHECKs officiels).
SQLite subsiste uniquement comme adaptateur de test isolé, jamais utilisé par
l'entrypoint API. Vérifié : `SELECT player_role, phase, state_version FROM games`
retourne les sessions API réelles.

## Backend

- `floor_03.py` : vote simultané secret, seuil min(2,n), +2 CR une fois sur le
  tour de succès, révélation post-résolution, branche d'échec P-D03-1/2/3 en
  configuration locale provisoire (voir LOCAL-RULES.md), engagements
  COOPERATE_NEXT (Défi 1 alternatif au veto DEFERRED).
- `floor_04.py` : marché YAML exact (prix/stocks), dépôt 3 cellules / 8 tours,
  échec −20 INT + sortie de secours, engagements DEPOSIT_PLEDGE (alternatif
  banque des dettes DEFERRED), documents = faits publics uniquement
  (alternatif marché noir DEFERRED).
- `agents.py` : politiques déterministes par profil YAML (Victor/Lena/Adrian/Emma),
  mémoire des promesses, aucun LLM (seam `AgentPolicy` pour P1-05/P1-06).
- `service.py` : session campagne étage 2 → 3 → 4 → handoff étage 5, projection
  publique impressions qualitatives uniquement.
- `api.py` : REST `POST /games`, tours étages 3/4, WebSocket `state.updated`,
  CORS restreint au frontend local, validation serveur (422 sur actions invalides).

## Frontend

- HUD des maquettes (ÉTAGE/TOUR/DÉFI, Fiche/Relations/Inventaire/Journal,
  « Les agents réfléchissent… », PM 6/PA 1, ÉTAT DU GROUPE), scènes = images
  originales locales copiées depuis `design/` (aucun CDN/webfont),
  dialogue AXIOME + choix `▶`, CONFIRMER LE TOUR.
- `Floor3Panel` : choix secret Coopérer/Garder, engagement de coopération,
  révélation des votes + voix de Noah après résolution.
- `Floor4Panel` : 4 étals (prix/stock), achat, dépôt (x/3), engagement de dépôt.

## Validation visuelle Chrome (Partie 12) — réelle

Parcours exécuté dans Chrome via l'outil navigateur : chargement (écran
d'erreur honnête si backend absent), étage 3 complet en 1 clic CONFIRMER
(porte ouverte tour 1 : Victor+Emma coopèrent, Lena/Adrian +2 CR), transition
automatique étage 4, tour de marché résolu avec agents. Captures comparées aux
maquettes `design/01_etages/etage_03_le_dilemme/map` et `etage_04_le_marche/map`.

Différence détectée puis corrigée : le panneau « ÉTAT DU GROUPE » passait en
pleine largeur sous le HUD ; déplacé en colonne droite fixe à côté de la carte
(conforme aux maquettes), re-vérifié par nouvelle capture.

Différences restantes assumées : typographie serif système locale (aucune
webfont distante autorisée) au lieu de la police pixel des exports ; la carte
est l'illustration originale en fond de scène, pas encore une grille Tiled
jouable (tâches officielles P2-01/P1-08 toujours WAITING) ; pas de déplacement
ZQSD ni de sprites animés dans cette slice.

## Tests réels exécutés

- Backend : `19 passed` (pytest, dont roundtrip PostgreSQL 17 réel conditionné
  par `AXIOME_TEST_PG_DSN`, handlers F03/F04 paramétrés n=1..4, déterminisme,
  confidentialité, API + WebSocket TestClient).
- Frontend : `lint` propre, `vitest` 4 passed, `build` OK (tsc + vite).
- Base : schéma officiel + migration appliqués sur PostgreSQL 17 vierge via
  `docker compose` (9 tables listées).

## Limites / non terminé (à intégrer, pas dissimulé)

1. Branche d'élimination étage 3 : proposition PENDING injectée localement ;
   `P2-03` reste `BLOCKED` tant que le propriétaire ne ratifie pas P-D03-1/2/3
   (le texte de P-D03-2 est contradictoire : « last … earliest »).
2. Pas de moteur global, de cartes Tiled, de Phaser, de déplacement, ni
   d'alimentation des tables officielles `turn_jobs`/`events` (Phase 1 :
   P1-01…P1-09 WAITING). Les étages 2 et 5 se connectent par les contrats
   dict documentés dans LOCAL-RULES.md (« Contrats d'intégration »).
3. Agents IA déterministes locaux ; pilote LLM P1-05/P1-06 non branché.
4. Aucun commit/push effectué ; branche `etage-3-4` inchangée.

## Commandes pour démarrer et tester

```bash
cp -n .env.example .env && docker compose up -d --wait
docker compose exec -T db psql -U axiome -d axiome -f - < AXIOME-docs/database/schema.sql
docker compose exec -T db psql -U axiome -d axiome -f - < backend/src/axiome/features/challenges_floors/migrations/001_postgres_floors34.sql
python3 -m venv /tmp/venv-f34 && /tmp/venv-f34/bin/pip install "fastapi" "uvicorn" "pytest" "httpx" "psycopg[binary]"
AXIOME_DATABASE_URL="postgresql://axiome:axiome_local_only@127.0.0.1:5433/axiome" \
AXIOME_TEST_PG_DSN="postgresql://axiome:axiome_local_only@127.0.0.1:5433/axiome" \
PYTHONPATH=backend/src /tmp/venv-f34/bin/python -m pytest backend/tests/challenges_floors/ -q
AXIOME_DATABASE_URL="postgresql://axiome:axiome_local_only@127.0.0.1:5433/axiome" \
PYTHONPATH=backend/src /tmp/venv-f34/bin/uvicorn axiome.features.challenges_floors.api:app --host 127.0.0.1 --port 8000
npm --prefix frontend ci && npm --prefix frontend run dev   # http://127.0.0.1:5173
npm --prefix frontend run lint && npm --prefix frontend test && npm --prefix frontend run build
```
