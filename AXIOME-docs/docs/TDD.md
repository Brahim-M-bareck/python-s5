# TDD — Architecture technique

Révision candidate 1.1. Références : [CONVENTIONS](CONVENTIONS.md), [RUNTIME](RUNTIME.md), [SECURITY](SECURITY.md), [MVP](MVP.md). Les règles de gameplay restent soumises à [ratification](../DECISIONS_A_VALIDER.md).

## Choix et responsabilités
[CDC] Python/FastAPI, React, PostgreSQL, REST + WebSocket, Docker. [D] TypeScript, Phaser, Tiled, Pydantic, SQLAlchemy/Alembic, Pytest, Vitest; monolithe modulaire. Les versions exactes sont verrouillées après le premier spike, non supposées ici. Le frontend n'arbitre aucune règle. La logique pure du moteur n'importe ni FastAPI, ni ORM, ni SDK LLM.

![Architecture logique](../diagrams/architecture.png){ width=95% }

| Module | Interface et responsabilité |
|---|---|
| domain | GameState, Character, TurnPlan, Event, Proposal; invariants |
| engine | validate, resolve, evaluate; snapshot entrant → état + événements |
| challenges | registre de handlers, règles YAML, états locaux, options |
| perception/social | projections, relations, engagement, preuves, messages |
| agents/memory | observation → plan; sélection et condensation d'événements |
| llm | protocol commun + adaptateurs cloud/local/mock |
| application | création, coordination tour, persistance, reprise |
| repositories | transaction, verrou, snapshots, journal |
| api | session, DTO publics, REST/WS et erreurs |
| frontend | Phaser carte/caméra/animation; React UI, store, client réseau |

Flux de dépendances : api → application → domain/engine/ports; adaptateurs DB/LLM implémentent ports, injection au démarrage. Pas de dépendance d'engine vers agents. Périmètre du backend accessible seulement au serveur; seul dossier d'assets public nettoyé est déployé au frontend.

## Concurrence et transaction de tour
![Séquence de résolution](../diagrams/sequence.png){ width=95% }

1. POST plan avec version attendue et clé idempotence. Transaction courte : vérification session, verrou ligne partie, vérification phase/version, enregistrement plan/intention et job RESOLVING unique; retour 202. Ne conserver aucun verrou SQL pendant l'appel LLM.
2. Worker récupère job via SELECT FOR UPDATE SKIP LOCKED, lease et fencing. Snapshot et contenu épinglés ; parallélisme borné globalement. `decision_deadline_at = accepted_at + 15 s` persisté dès acceptation, attente de job/quota incluse, jamais réinitialisé à la reprise. Aucun nouvel envoi LLM après la deadline.
3. Résolution pure puis transaction : verrouiller partie puis job, vérifier lease/fence/version/phase, enregistrer décisions retenues, événements et projection publique, snapshot et job DONE. Publication après commit par journal. Un worker périmé ne finalise pas. Résultats provisoires privés distincts des décisions appliquées. Erreur permanente : ERROR récupérable, sans boucle infinie.
4. Reconnexion récupère snapshot et événements autorisés; aucune garantie de transport « exactly once », mais déduplication et resynchronisation applicatives.

Numéros et versions : CONVENTIONS. Un seul job non terminal par partie, ERROR inclus. Lease candidat 45 s, indépendant de la deadline ; un crash peut donc dépasser 15 s avant reprise. D14 doit approuver un SLO de récupération distinct. Erreurs DB : rollback, aucune diffusion non persistée.

## Déterminisme, configurations et cartes
Handlers nommés et versionnés; parse YAML avec chargement sûr, schéma strict, contrôle des références, ID d'action unique, test de seuil, horodatage hors calcul logique. Pas d'eval, de Python injecté ni de code LLM. Un jeu épingle content_version + engine_version, y compris hash des cartes/handlers. Un changement de règle ne modifie pas une partie existante; migration explicite ou conserver version antérieure. Les YAML sont des modèles de configuration de handlers, qui restent à implémenter.

Contrat carte Tiled JSON : grille orthogonale, 32×32 px [B], couche tile terrain, collision booléenne, objets spawn (slot stable 0–3), interactable (object_id, action IDs, portée), door (blocked), exit et room. Identifiants uniques; dimensions proposées 16–24 cases par axe, carte accessible avec budgets de déplacement. Le serveur charge collisions et objets autoritaires; exporter une carte publique sans propriétés secrets, les objets non découverts sont projetés. Contrôler spawns disjoints, chemin vers chaque dispositif pour 1–4 survivants, absence de blocage. Les fichiers de cartes réels ne sont pas livrés dans ce dossier; map_ref est une cible de production.

## Périmètre de déploiement
Monorepo : backend/{domain,engine,challenges,agents,llm,memory,social,application,repositories,api,tests}, frontend/src/{game,components,services,stores}, content/{floors,characters,maps}, assets, docs, contracts. Compose : reverse proxy TLS en production, frontend statique, api, worker (même image backend), db PostgreSQL volume durable; profil optionnel llm local. Réseau interne DB/LLM, seuls ports HTTP(S) exposés. Migrations Alembic avant démarrage workers. Health liveness sans accès LLM; readiness vérifie DB et chargement configuration. Backups PostgreSQL automatisés, restauration vérifiée avant livraison.

Variables à documenter : DATABASE_URL, ALLOWED_ORIGINS, LLM_PROVIDER, LLM_BASE_URL, LLM_MODEL, LLM_API_KEY, LLM_TIMEOUT_SECONDS, MAX_LLM_CONCURRENCY, LLM_GAME_BUDGET, CONTENT_VERSION. Secrets exclusivement serveur. Logs game_id/job_id/turn_number/provider/latency/fallback_reason, jamais tokens/prompts/secrets. CORS/CSP restrictifs, limites taille/débit, Origin WS, texte sans HTML. Jeton de session opaque : pas de secret de signature supplémentaire nécessaire.

## Performance et disponibilité
[CDC] Action simple <1 s, décision moyenne <5 s, timeout max 15 s, ≥10 parties simultanées, ≥60 FPS ordinateur standard. [D] ACK de plan et lecture REST visés p95 <1 s, UI déplacement simulé immédiatement. Le tour stratégique peut attendre trois agents jusqu'à 15 s + résolution; la moyenne de 5 s doit être mesurée par agent séparément, également temps total. [B] Objectif résolution pure <50 ms, animation 60 FPS sur machine de référence à définir avec équipe. Une file bornée, quotas par partie/session, limite de tokens et fallback évitent saturation. Pour 70 tours max × 3 agents = 210 décisions par partie, 2 100 pour dix parties complètes, hors éventuels résumés. Budget configurable; mesure réelle indispensable.

## Diagrammes complémentaires
![États du cycle de jeu](../diagrams/states.png){ width=90% }

![Modèle UML du domaine](../diagrams/classes.png){ width=95% }
