# AXIOME — Annexes techniques

Révision : `edbd7f9`. Complément du [rapport](RAPPORT_PROJET.md). Aucun secret ni donnée de partie réelle n'est reproduit.

## Sommaire

- [A — API et exemples](#annexe-a)
- [B — Données](#annexe-b)
- [C — Installation et dépannage](#annexe-c)
- [D — Preuves et traçabilité](#annexe-d)
- [E — Glossaire](#annexe-e)

<a id="annexe-a"></a>
## A. API du serveur principal

### A.1 Contrats

**Tableau A1 — Endpoints effectivement montés par `axiome.main:app`**

| Méthode | Chemin | Corps | Réponse normale |
|---|---|---|---|
| GET | `/api/v1/health` | Aucun | 200, `status` |
| GET | `/api/v1/characters` | Aucun | 200, `characters` |
| POST | `/api/v1/games` | `character_id` parmi quatre identifiants | 201, `game_id`, `session_token`, `events`, `state` |
| GET | `/api/v1/games/{game_id}` | Aucun ; Bearer requis | 200, `state` |
| POST | `/api/v1/games/{game_id}/turns` | `action` (1–40 caractères), version entière non négative | 200, `events`, `state` |
| POST | `/api/v1/games/{game_id}/plan` | `plan` objet, version entière non négative | 200, `events`, `state` |

Les deux POST de jeu exigent le même Bearer. Les champs supplémentaires de l'enveloppe sont refusés. Les champs internes de `plan` sont validés ensuite par les adaptateurs et règles. La version est dans `state.version`, pas dans un champ ajouté à la racine de la réponse.

### A.2 Exemple minimal vérifiable sans exposer de jeton

Depuis la racine, dans un environnement préparé, cet exemple utilise le client de test local : il ne nécessite ni serveur distant ni base ni fournisseur. Il crée une application en mémoire, injecte explicitement l'absence de LLM et n'affiche pas le jeton.

```python
from fastapi.testclient import TestClient
from axiome.main import create_app
from axiome.features.challenges_floors.session.service import GameService, MemoryStore

app = create_app()
app.state.games = GameService(MemoryStore(), llm=None)
with TestClient(app) as client:
    created = client.post('/api/v1/games', json={'character_id': 'emma'})
    assert created.status_code == 201
    body = created.json()
    headers = {'Authorization': f"Bearer {body['session_token']}"}
    path = f"/api/v1/games/{body['game_id']}"
    restored = client.get(path, headers=headers)
    assert restored.status_code == 200
    assert restored.json()['state']['version'] == body['state']['version']
    print('Création et consultation : OK')
```

Pour lancer un script équivalent, utiliser le Python du backend avec le paquet installé comme en CI. Ne pas publier les réponses brutes de création dans un journal partagé : elles contiennent le secret de reprise.

Exemple d'intention F03, à envoyer uniquement après avoir atteint cet étage et avec la version effectivement reçue :

```json
{"kind": "floor3_turn", "choice": "cooperate"}
```

Il s'agit du contenu de `plan`, pas d'un corps POST complet. Les autres familles sont `talk` et `floor4_turn`. Une conversation utilise une cible et un sujet autorisé, pas du texte libre. Les identifiants d'options des étages purs doivent provenir de la vue courante.

### A.3 Erreurs et récupération

**Tableau A2 — Comportements attendus**

| Code | Traitement client recommandé par le contrat actuel |
|---|---|
| `BAD_REQUEST` | Corriger corps, types ou UUID |
| `INVALID_SESSION` | Vérifier la présence du Bearer |
| `NOT_FOUND` | Partie inconnue ou jeton erroné, volontairement indifférenciés |
| `STATE_CONFLICT` | Relire l'état avant une nouvelle décision |
| `INVALID_PLAN` | Relire les options et respecter la phase |
| `UNAVAILABLE` | Sauvegarde impossible ; réessayer après résolution du problème |
| `INTERNAL` | Erreur générique ; diagnostic serveur sans divulgation au client |

L'application secondaire `features/challenges_floors/api.py` expose des routes F03/F04 et `WS /games/{id}/ws`. Elle n'est pas montée dans le serveur principal et n'offre pas sa même politique Bearer. Ne pas utiliser son contrat comme documentation de l'API principale.

<a id="annexe-b"></a>
## B. Données réelles et schéma cible

### B.1 Sauvegarde principale

**Tableau A3 — Champs de `SavedGame`**

| Champ | Type | Fonction |
|---|---|---|
| `game_id` | Chaîne UUID | Identifiant de fichier et partie |
| `token_hash` | Chaîne | Empreinte, jamais jeton brut |
| `player` | Chaîne | Rôle humain |
| `seed` | Entier | Construction déterministe initiale |
| `actions` | Liste de chaînes ou objets | Commandes acceptées, ordre significatif |
| `decisions` | Dictionnaire indexé par version | Propositions LLM et métadonnées côté serveur |

Le document ne possède pas actuellement de version explicite du moteur. Les fichiers doivent rester hors des répertoires servis comme ressources publiques. Le remplacement temporaire/cible n'inclut pas de synchronisation explicite sur disque.

### B.2 DDL PostgreSQL de conception

**Tableau A4 — Neuf tables de `AXIOME-docs/database/schema.sql`**

| Table | Clé primaire | Références | Fonction cible |
|---|---|---|---|
| `games` | `id` | — | État canonique JSONB et versions |
| `game_sessions` | `game_id` | `games.id` | Empreinte unique du jeton et révocation |
| `turn_jobs` | `id` | `games.id` | Commande, idempotence, délai, bail et barrière |
| `llm_attempts` | `id` | `turn_jobs.id` | Réservation de coût et résultat d'appel |
| `turn_decisions` | `(job_id, role_id)` | `turn_jobs.id` | Décision retenue et source |
| `events` | `(game_id, seq)` | `games.id` | Événements internes avec audiences |
| `public_events` | `(game_id, seq)` | `games.id` | Projection publiable |
| `memory_summaries` | `(game_id, role_id, through_seq)` | `games.id` | Résumés de mémoire |
| `snapshots` | `(game_id, version)` | `games.id` | Instantanés historiques |

Le DDL impose notamment une échéance de décision quinze secondes après acceptation, l'unicité de `(game_id, idempotency_key)` et des contraintes de cohérence JSONB. Ces contraintes ne s'appliquent pas magiquement au journal fichier. Seule `games` est exploitée par le dépôt social décrit dans le rapport ; le test PostgreSQL n'a pas été exécuté.

```mermaid
erDiagram
    games ||--o| game_sessions : authentifie
    games ||--o{ turn_jobs : planifie
    turn_jobs ||--o{ llm_attempts : reserve
    turn_jobs ||--o{ turn_decisions : retient
    games ||--o{ events : historise
    games ||--o{ public_events : publie
    games ||--o{ memory_summaries : resume
    games ||--o{ snapshots : conserve
```

**Figure A1 — Relations du DDL cible, distinctes du stockage de campagne actuellement exécuté.**

<a id="annexe-c"></a>
## C. Installation, configuration et dépannage

### C.1 Prérequis et installation

Python 3.13 avec `venv`, Node 22 compatible avec `>=22.22.2 <23`, npm 10 et, pour la base optionnelle, Docker Compose. Les commandes suivantes sont fondées sur README, manifestes et CI. La réinstallation complète n'a pas été répétée dans l'environnement existant. Respecter la propriété de la chaîne d'outils définie par `AGENTS.md` avant toute modification de dépendances.

Depuis la racine, pour un environnement neuf :

```bash
python3.13 -m venv backend/.venv
backend/.venv/bin/python -m pip install --require-hashes -r backend/requirements.lock
backend/.venv/bin/python -m pip install --no-deps --no-build-isolation -e backend
npm --prefix frontend ci
```

Résultat attendu : dépendances verrouillées installées et paquet Python importable. Aucun changement de version ou régénération de verrou n'est requis pour lancer le jeu.

### C.2 Exécution locale

```bash
npm --prefix frontend run build
backend/.venv/bin/uvicorn axiome.main:app --app-dir backend/src --port 8000
```

Ouvrir `http://127.0.0.1:8000`. Dans un second terminal :

```bash
curl http://127.0.0.1:8000/api/v1/health
```

Résultat attendu : `{"status":"ok"}`. Le lancement doit rester monoprocessus. Configurer `AXIOME_SAVE_DIR` dans l'environnement avant démarrage pour conserver les parties après arrêt ; aucun chemin personnel n'est prescrit ici.

Pour le développement, configurer `VITE_API_URL` avec l'origine du backend local puis lancer `npm --prefix frontend run dev`. Vite écoute sur `http://127.0.0.1:5173`. Utiliser cette origine exacte : `localhost` n'est pas identique du point de vue CORS. Le serveur ne possède pas de proxy Vite configuré.

### C.3 Variables d'environnement — noms et portée seulement

**Tableau A5 — Configuration observée**

| Noms | Portée |
|---|---|
| `AXIOME_SAVE_DIR` | Répertoire privé de sauvegarde principale ; absence = mémoire |
| `VITE_API_URL` | Origine API du client Vite |
| `AXIOME_CAMPAIGN_LLM` | Activation explicite du LLM dans le serveur principal, lue dans le processus |
| `LLM_PROVIDER`, `LLM_BASE_URL`, `LLM_MODEL` | Sélection et destination de l'adaptateur compatible |
| `LLM_API_KEY`, `GROQ_API_KEY`, `XAI_API_KEY` | Noms alternatifs de secret fournisseur, exclusivement serveur |
| `LLM_TIMEOUT_SECONDS`, `LLM_MAX_OUTPUT_TOKENS` | Bornes de l'appel fournisseur |
| `AXIOME_DATABASE_URL`, `DATABASE_URL` | DSN pour la tranche sociale autonome |
| `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`, `DB_HOST`, `DB_PORT` | Compose et configuration de base de la tranche sociale |
| `AXIOME_TEST_PG_DSN` | Activation du test PostgreSQL réel |
| `PLAYWRIGHT_MODULE` | Module externe optionnel du script de test navigateur |

Les valeurs de configuration et secrets sont volontairement absents. L'adaptateur lit certains paramètres depuis `.env`, mais le drapeau d'activation de campagne provient directement de l'environnement du processus. Le client ne doit jamais recevoir les variables de clés.

### C.4 Base optionnelle

Après configuration locale des variables requises :

```bash
docker compose up -d --wait
docker compose ps
```

Résultat attendu : service `db` sain, PostgreSQL 17 accessible localement sur le port prévu par Compose, volume nommé conservé. Ces commandes n'ont pas été exécutées pour qualifier une base réelle dans ce rapport. Elles ne connectent pas la campagne principale à PostgreSQL.

Le script `backend/src/axiome/features/challenges_floors/migrations/001_postgres_floors34.sql` exige le DDL officiel appliqué à une base isolée. Aucun ordre destructif de réinitialisation n'est nécessaire pour consulter le rapport ; la stratégie de migration de production reste à construire.

### C.5 Vérifications reproductibles

Depuis `backend/` :

```bash
.venv/bin/ruff check .
.venv/bin/python -m pytest -q
```

Depuis `frontend/` :

```bash
npm run lint
npm test
npm run build
```

Depuis la racine :

```bash
python3 -B AXIOME-docs/validate_docs.py
```

Le validateur documentaire a fonctionné avec le Python système disponible, disposant de PyYAML, jsonschema et referencing. Leur disponibilité dans le venv backend n'est pas présumée. Mypy et mesure de couverture ne font pas partie des dépendances verrouillées vérifiées.

### C.6 Dépannage

**Tableau A6 — Diagnostic opérationnel**

| Symptôme | Cause à vérifier | Action |
|---|---|---|
| Page absente mais API disponible | Build `frontend/dist` absent au démarrage | Construire puis redémarrer le backend |
| Erreur CORS en développement | Origine différente de `127.0.0.1:5173` | Utiliser l'origine autorisée et vérifier `VITE_API_URL` |
| Partie perdue après arrêt | `MemoryStore` utilisé | Configurer un stockage fichier avant création |
| 404 avec un UUID connu | Jeton perdu ou erroné | Vérifier la session d'onglet ; pas de récupération sans jeton |
| 409 | Version périmée | Relire l'état, ne pas rejouer aveuglément |
| 503 | Écriture de sauvegarde impossible | Vérifier espace et droits du répertoire privé |
| LLM inactif | Activation ou configuration incomplète | Vérifier les noms de paramètres, sans afficher les secrets |
| Test PostgreSQL ignoré | DSN de test absent | Utiliser une base de test isolée et la variable dédiée |
| Avertissement Vite | Chunk Phaser volumineux | Build valide ; profilage et découpage à envisager |

<a id="annexe-d"></a>
## D. Preuves de test et traçabilité

### D.1 Résultats observés

```text
Backend : 1536 passed, 1 skipped, 1 warning,
          679 subtests passed in 47.40s
Frontend : Test Files 18 passed (18)
           Tests 114 passed (114)
           Duration 1.05s
```

Le test ignoré est `backend/tests/challenges_floors/test_postgres.py`, faute de `AXIOME_TEST_PG_DSN`. L'avertissement concerne la dépréciation du client httpx par Starlette. Les sous-tests ne sont pas additionnés aux tests principaux.

Le validateur confirme 17 schémas, 187 références JSON locales, 12 exemples, 3 fixtures de branches, 10 configurations, 4 profils et 14 cas négatifs rejetés. Il signale dix cartes référencées absentes. Il n'exécute pas le SQL ni le moteur. Ruff, ESLint et le build ont réussi ; Vite avertit sur la taille du bundle Phaser.

### D.2 Matrice de traçabilité

**Tableau A7 — Affirmations et preuves dans les sources**

| Affirmation | Source primaire |
|---|---|
| Huit étages et arrêt F08 | `session/floors.py`, `REGISTRY` |
| Rejeu seulement si cache absent ou version divergente | `session/service.py`, `_open` |
| Verrou global | `GameService.__init__`, `view`, `play` |
| Journal sans version moteur | Dataclass `SavedGame` |
| Propositions LLM rejouées | `session/decision_log.py`, `service._replay` |
| Métadonnées dans projection sociale | `social_service.py`, `public_state`, `ai_status` |
| Déplacement x puis y | `common/social/movement.py` |
| SQL direct, non ORM | `session/repositories.py`, `PostgresRepository` |
| Dossiers uniquement autorisés | `floor_08/projection.py`, `rules.can_read` |
| Bulletin non publié | `floor_07/rules.py`, `resolve_turn` |
| Validation par couches | `session/router.py`, `session/social_floors.py` |
| Requêtes et session client | `frontend/src/features/challenges_floors/shared/api.ts` |
| Contrôles automatisés actifs | `.github/workflows/ci.yml` |

Les chemins backend abrégés sont relatifs à `backend/src/axiome/features/challenges_floors/`. La lecture du code est une preuve statique ; elle ne remplace pas une mesure de charge ou un audit de sécurité complet.

### D.3 Informations non vérifiées

Couverture moteur, mypy, fonctionnement réel PostgreSQL, taux brut de validité LLM sur un échantillon représentatif, délais réseau, dix parties concurrentes, FPS, conformité WCAG, restauration hors hôte, composition officielle et contribution individuelle du groupe. Les essais navigateur du rendu PDF documentaire, s'ils sont utilisés, ne qualifient pas le jeu.

<a id="annexe-e"></a>
## E. Glossaire

**Tableau A8 — Terminologie**

| Terme | Définition dans ce projet |
|---|---|
| Action | Intention acceptée ou refusée par un étage |
| Projection | Sous-ensemble d'état autorisé pour un destinataire |
| Audience | Ensemble des destinataires d'un événement |
| Rejeu | Reconstruction par réapplication du journal de commandes |
| Graine | Entrée initiale contrôlant les choix pseudo-aléatoires |
| Handoff | Données transmises d'un étage au suivant |
| Repli | Décision locale employée si la proposition externe est inutilisable |
| LLM | Modèle de langage externe proposant des décisions |
| ASGI | Interface Python de serveur adaptée notamment aux applications asynchrones |
| JSONB | Représentation structurée JSON de PostgreSQL |
| Bail / barrière | Mécanismes cibles de réservation de travail et rejet d'un worker périmé |
| INT / CR | Intégrité / crédits |
| D01–D17 | Décisions normatives du projet |
| PENDING | Définition ou arbitrage encore en attente |

Les extraits Python importants sont intégrés et commentés dans le chapitre 4 du rapport ; le code complet reste dans les modules cités.
