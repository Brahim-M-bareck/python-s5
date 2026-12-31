# 4. Réalisation du backend — plan détaillé uniquement

Ce chapitre sera rédigé ultérieurement. Le plan ci-dessous décrit les sections à développer, leurs sources et leur état au commit `f73fcd0`. « Fait » signifie que le mécanisme existe dans le périmètre indiqué, et non que toutes les exigences de la campagne finale sont satisfaites.

Sauf mention contraire, les chemins sont relatifs à `backend/src/axiome/features/challenges_floors/`.

## 4.1. Construction de l'application Python

- **Contenu à développer :** fabrique `create_app`, composition des services, enregistrement des routes, traitement des erreurs et service des ressources locales.
- **Fichiers concernés :** `backend/src/axiome/main.py`, `session/router.py`, `session/service.py`.
- **État : fait** pour l'application principale actuelle.
- **Implémentation actuelle / prévu :** distinguer le processus principal HTTP de la cible comportant une coordination durable des tours.
- **Extrait envisagé :** instanciation de `GameService` avec le stockage choisi.

## 4.2. Modélisation du domaine avec Python

- **Contenu à développer :** `dataclass`, `StrEnum`, collections, annotations, protocoles et exceptions ; distinction entre données et règles.
- **Fichiers concernés :** `common/events.py`, `common/options.py`, `common/bonds.py`, `floor_01/state.py`, `floor_02/state.py`, `models.py`.
- **État : fait** pour les modèles locaux des étages 1–4 ; **partiel** pour leur unification.
- **Implémentation actuelle / prévu :** expliquer les relations par paire des premiers étages et les relations directionnelles des suivants ; ne pas inventer un modèle global déjà commun.
- **Extrait envisagé :** une petite classe de données et une méthode de modification bornée des points.

## 4.3. Résolution d'un tour et machines à états

- **Contenu à développer :** actions légales, collecte des décisions, application des effets, production des événements et changement de phase.
- **Fichiers concernés :** `floor_01/engine.py`, `floor_01/wrist.py`, `floor_01/door.py`, `floor_02/engine.py`, `floor_02/dossier.py`, `floor_02/desk.py`, `floor_02/vote.py`.
- **État : fait** pour les règles locales des étages 1 et 2.
- **Implémentation actuelle / prévu :** présenter les règles réellement codées et signaler leur écart avec le catalogue approuvé.
- **Extrait envisagé :** validation d'une action dans `play`, puis délégation à la résolution de la phase.

## 4.4. Défis des étages 3 et 4

- **Contenu à développer :** énigme, coopération, engagements, marché, inventaire, contribution au réacteur et issues locales.
- **Fichiers concernés :** `floor_03.py`, `floor_04.py`, `models.py`, `service.py`.
- **État : fait** pour les mécanismes locaux ; **partiel** au regard des règles normatives.
- **Implémentation actuelle / prévu :** comparer explicitement le puzzle et sa pénalité au dilemme avec élimination prévu ; distinguer la sortie locale de la fin de campagne.
- **Sources de clarification :** `docs/floors-3-4/LOCAL-RULES.md`, `docs/DECISIONS_APPROVED.md`.

## 4.5. Continuité de la campagne

- **Contenu à développer :** choix du moteur actif, transfert 1→2, adaptation 2→3, conservation de l'identifiant et de la version.
- **Fichiers concernés :** `session/campaign.py`, `session/floors34_adapter.py`, `floor_02/state.py`.
- **État : partiel** : les étages 1–4 sont reliés ; les étages 5–10 ne sont pas implémentés.
- **Implémentation actuelle / prévu :** expliquer les données conservées et celles initialisées à vide ; distinguer les données de transition vers l'étage 5 d'un cinquième étage jouable.
- **Preuve à commenter :** tests de continuité dans `backend/tests/unit/challenges/session/test_floors34_continuous.py`.

## 4.6. API, validation et contrôle d'accès

- **Contenu à développer :** modèles Pydantic, dépendances FastAPI, jeton, identification de la partie, version attendue et réponses d'erreur.
- **Fichiers concernés :** `session/router.py`, `session/service.py`, `backend/src/axiome/main.py`.
- **État : fait** pour les routes principales actuelles ; **partiel** par rapport au contrat API complet.
- **Implémentation actuelle / prévu :** opposer la réponse synchrone actuelle à l'accusé de réception et à l'idempotence documentés comme cible.
- **Preuve à commenter :** erreurs de session, action refusée et conflit dans `backend/tests/unit/challenges/session/test_api.py`.

## 4.7. Sauvegarde, rejeu et erreurs de stockage

- **Contenu à développer :** `SavedGame`, protocole `GameStore`, stockage mémoire/fichiers, journal d'actions, reconstruction et annulation d'une confirmation en cas d'échec d'écriture.
- **Fichiers concernés :** `session/service.py`, `session/floors34_adapter.py`.
- **État : fait** dans le périmètre déterministe actuel.
- **Implémentation actuelle / prévu :** préciser les limites du verrou local et l'absence de versions moteur/contenu dans la sauvegarde principale ; distinguer cette solution de la restauration cible.
- **Preuves à commenter :** reprise après redémarrage et panne de disque simulée dans les tests de session.

## 4.8. Persistance PostgreSQL

- **Contenu à développer :** connexion Psycopg, requêtes paramétrées, écriture JSONB, ajout ou mise à jour et relecture.
- **Fichiers concernés :** `postgres_repository.py`, `service.py`, `migrations/001_postgres_floors34.sql`, `AXIOME-docs/database/schema.sql`.
- **État : partiel** : dépôt disponible pour l'application distincte, non utilisé par `GameService`.
- **Implémentation actuelle / prévu :** préciser l'usage de `games` et le statut documentaire des autres tables ; ne pas présenter SQLAlchemy ou Alembic comme intégrés.
- **Vérification à compléter :** `backend/tests/challenges_floors/test_postgres.py`, ignoré lors de la vérification de référence faute de configuration dédiée.

## 4.9. Politiques d'agents et intégration LLM

- **Contenu à développer :** politiques déterministes, profils, mémoire locale, observation, proposition externe, validation et repli.
- **Fichiers concernés :** `floor_01/agents.py`, `floor_02/agents.py`, `agents.py`, `models.py`, `llm_adapter.py`, `service.py`, `session/floors34_adapter.py`.
- **État : fait** pour les politiques déterministes ; **partiel** pour le LLM et la mémoire générale.
- **Implémentation actuelle / prévu :** expliquer pourquoi la campagne reliée désactive le LLM ; différencier concurrence locale des appels et coordination durable prévue.
- **Vérifications à compléter :** fournisseur retenu, délais réels, validité brute des réponses et coûts [À COMPLÉTER].

## 4.10. Projections, dialogues et confidentialité

- **Contenu à développer :** sélection explicite des champs, impressions qualitatives, filtrage des événements, textes déterministes et traduction.
- **Fichiers concernés :** `floor_01/projection.py`, `floor_02/projection.py`, `service.py`, `session/floors34_adapter.py`, `common/translate.py`, `translations/`.
- **État : fait** pour des projections et cas de test ciblés ; **partiel** pour la conformité globale et la disponibilité du français.
- **Implémentation actuelle / prévu :** distinguer les étages 1–2 multilingues des étages 3–4 arabes ; rappeler le besoin de validation sur toute la campagne.
- **Preuve à commenter :** marqueurs privés absents des réponses et audience conservée dans les tests de continuité.

## 4.11. WebSocket et synchronisation

- **Contenu à développer :** ouverture de connexion, projection initiale, diffusion de `state.updated` et fermeture.
- **Fichiers concernés :** `api.py` ; côté consommateur distinct, `frontend/src/features/challenges_floors/App.tsx`.
- **État : partiel** : mécanisme disponible dans l'application distincte uniquement.
- **Implémentation actuelle / prévu :** distinguer la diffusion en mémoire du protocole prévu d'authentification, de journal durable et de resynchronisation.

## 4.12. Vérification de la réalisation

- **Contenu à développer :** tests représentatifs de règles, déterminisme, confidentialité, API et reprise ; limites des résultats.
- **Fichiers concernés :** `backend/tests/unit/challenges/`, `backend/tests/challenges_floors/`, `backend/tests/conftest.py`, `backend/pyproject.toml`.
- **État : suite existante exécutée**, qualification globale **partielle**.
- **Résultats de référence :** commit `f73fcd0`, 1 053 tests réussis, 679 sous-tests réussis et un test PostgreSQL ignoré. Le relevé complet de l'environnement et le rapport de couverture restent [À COMPLÉTER].
- **Suite du rapport :** réserver l'analyse détaillée des mesures et de la validation globale aux chapitres ultérieurs, sans transformer ce plan en chapitre rédigé.
