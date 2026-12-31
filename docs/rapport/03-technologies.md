# 3. Technologies utilisées

## 3.1. Place de Python dans le projet

Python porte la logique principale d'AXIOME : états de partie, règles, agents, validation métier, projections et sauvegardes. Ces usages constituent le centre du projet pour le cours « Préparation Certificat Python ».

Le manifeste `backend/pyproject.toml` déclare Python `>=3.13,<3.14`. Les dépendances sont fixées dans `backend/requirements.lock`. Ces fichiers décrivent l'environnement attendu, sans établir la compatibilité avec d'autres versions.

### 3.1.1. Classes, données et énumérations

Les classes regroupent les données et opérations d'une responsabilité : `GameService` gère les parties, `FloorOneGame` organise le premier étage. Les `dataclass` simplifient les classes de données en générant notamment leur initialisation.

Les dictionnaires associent un personnage à ses points. Les listes conservent l'ordre des événements. Les ensembles représentent des appartenances sans doublons ; les ensembles immuables représentent notamment une paire de personnages indépendamment de son ordre.

Les énumérations `StrEnum` nomment les phases. Une comparaison avec `Phase.FINISHED` exprime ainsi clairement qu'un défi est terminé.

### 3.1.2. Typage et contrats internes

Les annotations décrivent les paramètres, les résultats et les structures attendues. Elles facilitent la lecture, mais ne remplacent pas automatiquement une validation à l'exécution. Le projet utilise Pydantic à l'entrée HTTP et des contrôles métier dans les moteurs pour cette validation effective.

Les protocoles de `typing` définissent des interfaces structurelles. `GameStore` exige `load` et `save` : le service peut recevoir un stockage mémoire ou disque sans connaître ses détails. Cette séparation facilite les tests.

Les exceptions donnent un nom aux échecs attendus. Une action illégale, un état dépassé ou une sauvegarde impossible ne sont pas la même situation. Les routes les traduisent en réponses HTTP adaptées. Le domaine reste ainsi distinct des conventions du transport réseau.

### 3.1.3. Hasard reproductible et politiques déterministes

La bibliothèque standard fournit `random.Random`, utilisé avec une graine propre à la partie. Cet extrait de `backend/src/axiome/features/challenges_floors/floor_01/state.py` montre l'initialisation et le tirage de l'ordre des personnages :

```python
rng = Random(seed)
```

```python
order = list(CHARACTERS)
rng.shuffle(order)
state.next_of = {who: order[(i + 1) % len(order)] for i, who in enumerate(order)}
```

Ces extraits proviennent de `new_state`, dont les autres initialisations sont omises. À conditions logiques identiques, la graine permet de reproduire les tirages. Le déterminisme n'empêche donc pas la diversité entre les parties.

Les agents de la campagne principale appliquent des politiques déterministes. Les fonctions des étages 1–2 et la classe `DeterministicAgents` des étages 3–4 choisissent selon des règles programmées. Elles peuvent exploiter des relations, des ressources ou des souvenirs, mais elles n'apprennent pas un modèle pendant le jeu. Cette distinction évite de présenter toute décision automatique comme le résultat d'un LLM.

## 3.2. FastAPI, Pydantic et Uvicorn

FastAPI relie le navigateur aux services Python. Les décorateurs définissent les routes, les dépendances fournissent le service et le jeton, et les réponses sont sérialisées en JSON.

Pydantic contrôle les corps de requête : personnage autorisé, taille d'une action, version non négative et refus des champs supplémentaires selon le modèle. La validation structurelle est complémentaire du moteur. Un entier bien formé peut être une version ancienne, et une action correctement encodée peut rester interdite.

Uvicorn exécute l'application ASGI. Cette interface permet à FastAPI de prendre en charge HTTP et WebSocket. Elle n'implique cependant pas que toute la logique métier soit asynchrone : les routes principales de campagne appellent des services synchrones. Le manifeste déclare FastAPI `0.168.4`, Pydantic `2.14.4` et Uvicorn `0.58.0` ; il s'agit des versions déclarées dans le dépôt étudié.

### Comparaison avec Django et Flask

Django intègre notamment un ORM, une administration et une authentification. AXIOME ne demande pas de comptes et concentre sa logique sur un moteur spécifique : FastAPI correspond au besoin visible d'une API JSON autour de services Python.

Flask permet aussi de construire une API légère, en composant les bibliothèques nécessaires à la validation. FastAPI apporte directement l'intégration avec les annotations et Pydantic utilisée dans le projet.

Cette comparaison n'est ni une mesure de performances ni un choix collectif attesté. Les motivations discutées par l'équipe restent [À COMPLÉTER].

## 3.3. PostgreSQL et accès aux données

PostgreSQL est la base imposée par le cahier des charges. Le fichier `compose.yaml` déclare un service PostgreSQL 17, une vérification de disponibilité et un volume persistant. Le schéma de conception combine des colonnes relationnelles, des clés étrangères, des contraintes et des documents JSONB.

JSONB permet de conserver des états variables selon l'étage, tandis que les contraintes relationnelles organisent sessions et événements. Cet intérêt ne démontre pas l'utilisation du schéma complet.

**Implémentation actuelle.** Le dépôt `PostgresRepository` exécute des requêtes paramétrées avec Psycopg, déclaré en version `3.3.10`. Il conserve les instantanés de l'application distincte 3–4 dans la table `games`. La campagne principale utilise encore un autre contrat de stockage, avec `MemoryStore` et `FileStore`. Un adaptateur SQLite existe également pour des tests du service 3–4 ; SQLite n'est pas la base cible du projet.

**Prévu.** PostgreSQL doit être intégré au cycle complet de campagne et aux procédures de restauration. SQLAlchemy et Alembic sont déclarés parmi les dépendances, mais le code applicatif exploré ne les emploie pas. Il serait donc incorrect de décrire un ORM SQLAlchemy ou une chaîne de migrations Alembic déjà opérationnels.

## 3.4. Intégration partielle du modèle de langage

Le fichier `llm_adapter.py` contient un adaptateur vers une API compatible avec le format OpenAI. Il utilise `urllib.request`, `json` et des variables d'environnement, sans SDK LLM dédié. L'observation et l'instruction sont envoyées au service ; la réponse doit fournir une proposition structurée. Une erreur réseau, un délai dépassé ou une proposition inexploitable conduit au repli prévu par le code.

Dans le service 3–4, `ThreadPoolExecutor` permet de demander plusieurs propositions concurremment. Cette possibilité ne représente pas une file durable de travaux : elle ne persiste pas à elle seule la coordination après un arrêt du processus.

**Implémentation actuelle.** L'adaptateur est optionnel dans l'application distincte. La campagne principale le désactive pour conserver le rejeu déterministe. Les mémoires locales contiennent des informations structurées et un historique limité de conversations ; elles ne constituent pas un système général de résumé automatique par LLM.

**Prévu.** Les trois agents doivent exploiter le modèle externe dans un cadre contrôlé, avec mémoire, validation et limitation des coûts. Le fournisseur, le modèle retenu, le budget et les résultats de qualification restent [À COMPLÉTER]. La présence d'un exemple de fournisseur dans le dépôt ne suffit pas à établir ce choix pour la livraison.

## 3.5. React, TypeScript et Phaser

React organise les écrans de sélection, les panneaux d'information, les dialogues et les interactions. TypeScript décrit les données manipulées par ces composants. Phaser prend en charge les scènes graphiques, les images et les animations. Les dépendances déclarées sont React `19.3.1`, Phaser `4.3.0` et TypeScript `6.0.3`.

Le frontend transmet les intentions et affiche les réponses. Il ne doit attribuer ni récompense ni succès de défi : cette responsabilité reste dans le backend Python.

Vite fournit le serveur de développement et la construction. Le manifeste attend Node.js `>=22.22.2 <23` et npm `>=10 <11`. Les ressources sont locales ; `assets/public/audio/CREDITS.md` documente les sources audio, sans constituer un audit de tous les assets.

## 3.6. Tests, outillage et configuration

Pytest exécute les tests backend, y compris des classes fondées sur `unittest`. Le client de test FastAPI permet de vérifier des requêtes sans démarrer un serveur réseau séparé. Les cas existants portent notamment sur les règles, les actions interdites, les projections, les transitions et la reprise après redémarrage. Vitest exécute les tests frontend. Des scripts de navigateur existent aussi, mais leur présence ne prouve pas leur exécution dans chaque vérification.

Les résultats obtenus pendant l'exploration correspondent précisément au commit `f73fcd0` : 1 053 tests backend réussis, 679 sous-tests réussis, un test PostgreSQL ignoré, et 56 tests frontend réussis. Le test PostgreSQL exige une configuration dédiée qui n'était pas fournie pour cette exécution. Les appels LLM réels n'ont pas servi à qualifier les agents pendant cette vérification. Aucun pourcentage de couverture ni résultat de performance n'est déduit de ces nombres.

Ruff et ESLint sont configurés pour l'analyse du code Python et TypeScript. Le script de construction frontend inclut une vérification TypeScript. **Implémentation actuelle.** Les outils et commandes sont présents, mais aucune chaîne CI versionnée n'a été trouvée dans le dépôt exploré. **Prévu.** Les vérifications doivent être intégrées à un processus reproductible avant livraison. Les résultats de lint et de construction pour cette revue restent [À COMPLÉTER].

Docker Compose prépare actuellement la base de données, sans conteneuriser toute l'application. Les variables utiles comprennent `AXIOME_SAVE_DIR` pour les sauvegardes principales et `VITE_API_URL` pour l'adresse du backend côté frontend. L'application distincte utilise notamment `AXIOME_DATABASE_URL`, `DATABASE_URL`, `LLM_PROVIDER`, `LLM_BASE_URL`, `LLM_MODEL`, `LLM_API_KEY` et `LLM_TIMEOUT_SECONDS`. Le rapport ne reproduit aucune valeur de secret.

Git rattache les constats aux versions du code. Ses dates ne mesurent ni la durée du travail ni les contributions individuelles, à compléter par l'équipe.
