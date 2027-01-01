# AXIOME — Rapport de projet universitaire

**Conception et réalisation en Python d'un jeu 2D de simulation sociale et stratégique**

Projet de semestre 5 — Développement Python  
Révision étudiée : `edbd7f9` — branche `feature/floors-7-8`  
Date de l'étude : 1er janvier 2027

L'établissement, l'encadrant et la composition officielle du groupe ne sont pas renseignés dans les sources examinées. Ils ne sont donc pas inventés dans cette présentation.

## Résumé

AXIOME met en scène un joueur humain et trois personnages autonomes confrontés à des épreuves de coopération, d'allocation de ressources et de contrôle de l'information. Le produit demandé comprend dix étages ; la version étudiée en réalise huit, avec un arrêt provisoire au bilan du huitième. Son apport principal est un backend Python/FastAPI séparant règles métier, orchestration, projections et persistance. Les agents suivent des politiques déterministes ; un modèle de langage peut proposer des décisions aux étages 3 et 4, sous validation du moteur et avec repli local.

L'étude repose sur l'inspection des sources, contrats, manifestes et tests, ainsi que sur l'exécution des contrôles disponibles. La campagne principale conserve un journal d'actions en mémoire ou dans des fichiers JSON. Une persistance PostgreSQL distincte existe pour la tranche sociale. Les vérifications donnent 1 536 tests backend réussis, un test PostgreSQL ignoré et 114 tests frontend réussis. Elles ne constituent ni une mesure de couverture ni une qualification de performance. Le rapport analyse prioritairement les garanties et limites de la réalisation Python.

**Mots-clés :** Python, FastAPI, moteur déterministe, simulation sociale, API REST, persistance, validation, agents autonomes, React, Phaser.

## Sommaire

- [Introduction](#introduction)
- [Chapitre 1 : Présentation et analyse des besoins](#chapitre-1)
- [Chapitre 2 : Conception](#chapitre-2)
- [Chapitre 3 : Technologies et outils](#chapitre-3)
- [Chapitre 4 : Réalisation du backend en Python](#chapitre-4)
- [Chapitre 5 : Frontend](#chapitre-5)
- [Chapitre 6 : Tests et déploiement](#chapitre-6)
- [Conclusion et perspectives](#conclusion)
- [Bibliographie et annexes](#references)

Les diagrammes sont regroupés dans [DIAGRAMMES.md](DIAGRAMMES.md). Les procédures détaillées figurent dans [ANNEXES.md](ANNEXES.md), et les références dans [BIBLIOGRAPHIE.md](BIBLIOGRAPHIE.md).

<a id="introduction"></a>
## INTRODUCTION

Les jeux de stratégie sociale constituent un terrain pertinent pour la programmation Python : leur complexité provient de l'articulation entre états, règles, décisions autonomes et informations inégalement accessibles. AXIOME propose de faire progresser quatre personnages dans un bâtiment de dix étages. Un humain en contrôle un ; trois agents contrôlent les autres. Ressources, promesses et informations privées créent des intérêts parfois contradictoires.

La problématique est la suivante : **comment construire un jeu social reproductible lorsque certaines décisions peuvent provenir d'un service d'intelligence artificielle externe, tout en maintenant l'autorité des règles et la confidentialité ?** Elle conduit à séparer proposition, validation et présentation. Ces responsabilités appartiennent respectivement aux politiques ou au LLM, au moteur Python et au client graphique.

L'objectif général est une expérience complète à dix étages. Les objectifs techniques sont la modélisation des défis, une API, la cohérence des tours, la reprise des parties et un rendu 2D. La motivation pédagogique réside dans l'emploi conjoint des protocoles Python, des tests, de la gestion des erreurs et de la collaboration Git. Les artefacts attestent ces pratiques ; les apprentissages individuels ne peuvent être certifiés par le dépôt seul.

Le périmètre étudié correspond à la révision indiquée en couverture. Il inclut huit étages réalisés, deux applications FastAPI et deux mécanismes de sauvegarde. Les fonctionnalités futures ne sont pas décrites comme achevées. Aucun fichier applicatif n'est modifié pour cette étude.

La méthode combine inventaire, lecture des exigences et arbitrages, suivi des appels entre client et moteur, inspection des projections, tests et consultation des documentations officielles. Un commentaire ou un nom de classe ne suffit pas à démontrer une garantie. Les affirmations distinguent donc observation du code, résultat exécuté et amélioration proposée.

Le premier chapitre formalise les besoins ; le deuxième expose la conception ; le troisième compare les technologies. Le quatrième, central, analyse Python en profondeur. Le cinquième présente le client, le sixième les tests et l'exploitation. La conclusion distingue acquis et perspectives.

<a id="chapitre-1"></a>
## CHAPITRE 1 : PRÉSENTATION ET ANALYSE DES BESOINS

### 1.1 Présentation générale du projet

AXIOME est un jeu 2D au tour par tour. Les épreuves concernent codes secrets, coopération, marché, coordination radio, pénurie, tribunal et publication de dossiers. Les identifiants stables des personnages sont `victor`, `lena`, `adrian` et `emma`. Le serveur principal est `backend/src/axiome/main.py`. Les fonctionnalités réalisées sont concentrées dans `features/challenges_floors/`, côté Python et TypeScript.

### 1.2 Contexte et problématique

La difficulté dépasse la génération d'une réponse d'agent : une proposition incorrecte ne doit ni altérer les règles, ni révéler un secret, ni changer une partie au rechargement. Simultanéité, autorisation et reproductibilité sont donc structurantes.

L'ordre d'autorité documentaire est : cahier des charges, décisions approuvées, plan `AXIOME-docs/`, puis maquettes. Ces dernières ne créent aucune règle. Les YAML conservent encore des statuts `PENDING` malgré plusieurs ratifications dans `docs/DECISIONS_APPROVED.md` : le dépôt n'est pas entièrement synchronisé.

### 1.3 Objectifs généraux et spécifiques

Les objectifs sont dix défis, trois agents, des interactions sociales, une représentation 2D et une sauvegarde fiable. D01 attribue à Victor une arrivée au dixième étage avec un allié vivant, à Lena une arrivée seule, à Adrian l'échec provoqué de deux alliances sans découverte et à Emma l'arrivée des quatre personnages à l'étage 5. Leur évaluation à chaque tour n'est pas implémentée.

Le scénario amélioré en arabe présent dans le dépôt inspire notamment les deux premiers étages. Il réattribue certains archétypes : Victor manipulateur, Lena analyste, Adrian solitaire, Emma protectrice. Ces libellés sont exposés par `common/characters.py`, contrairement aux profils YAML. Noah constitue une figure narrative, pas un cinquième agent. Cet écart appelle un arbitrage documentaire plutôt qu'une règle inventée.

### 1.4 Identification des acteurs

**Tableau 1 — Acteurs et responsabilités**

| Acteur | Responsabilité | Limite |
|---|---|---|
| Joueur | Choisir un personnage et des intentions | Ne décide pas des conséquences métier |
| Agents locaux | Sélectionner des actions selon état et mémoire | Soumis aux règles |
| Fournisseur LLM facultatif | Proposer une décision structurée | Aucun pouvoir d'arbitrage |
| Backend | Valider, résoudre, sauvegarder, projeter | Respecter les contrats et droits |
| Client | Afficher, animer, transmettre | Non autoritaire |
| Contributeurs et intégrateur | Réaliser et arbitrer les contrats | Propriété des fichiers et décisions PENDING encadrées |

### 1.5 Étude des besoins fonctionnels

**Tableau 2 — Besoins et réalisation**

| Besoin | État vérifié |
|---|---|
| Création et reprise anonymes | Réalisées avec UUID et jeton opaque |
| Dix étages jouables | Huit réalisés ; F09/F10 absents du code |
| Agents autonomes | Politiques locales ; LLM facultatif en F03/F04 |
| Négociation et trahison | Dialogues structurés et engagements réalisés |
| Alliances D04 et incitation D07 | Non réalisées intégralement |
| Victoire individuelle D01 | Non évaluée |
| Sauvegarde durable | Journal JSON optionnel et rejeu |
| WebSocket de campagne | Absent du serveur principal |

### 1.6 Étude des besoins non fonctionnels

Le CDC exige une action simple en moins d'une seconde, une décision IA en moins de cinq secondes en moyenne avec repli à quinze secondes au maximum, dix parties simultanées et soixante images par seconde. Aucun de ces seuils n'est qualifié par les tests exécutés.

La sécurité impose de protéger jetons et informations privées. La fiabilité demande une sauvegarde cohérente avant publication. La maintenabilité suppose des règles indépendantes du transport. La montée en charge exige de dépasser le verrou global actuel. L'utilisabilité comprend retours d'erreur, options compréhensibles et localisation française, anglaise et arabe.

### 1.7 Spécifications fonctionnelles

Une partie commence à F01. Le client adresse une intention avec la version affichée. Une action refusée ne doit pas créer de nouvel enregistrement. Les survivants progressent via le registre ; F03→F04 est automatique. F08 se termine provisoirement au bilan, sans victoire de campagne.

Les relations sont affichées sous forme d'impressions (`ALLY`, `NEUTRAL`, `WARY`, `HOSTILE`), jamais comme matrice chiffrée. `ALLY` ne prouve pas l'existence d'une alliance D04. Les dialogues actuels sont structurés ; le texte libre humain prévu par D09 n'est pas réalisé.

### 1.8 Cas d'utilisation

Les cas principaux sont : choisir un rôle, créer, consulter, jouer, négocier, passer à l'étage suivant et reprendre. « Jouer » exige jeton valide et version courante. Le résultat comprend événements et état ; les alternatives sont conflit, action illégale ou panne de sauvegarde. La figure 3 représente ces interactions.

### 1.9 Contraintes et limites du projet

La pile est imposée par les règles du dépôt. Le domaine pur ne doit importer ni framework web, ni ORM, ni SDK LLM. Les ressources client sont locales. Certaines définitions d'objectifs restent à ratifier. Les identités Git ne suffisent pas à établir la composition officielle du groupe ou la répartition exacte du travail.

<a id="chapitre-2"></a>
## CHAPITRE 2 : CONCEPTION

### 2.1 Architecture générale du système

L'application est un monolithe modulaire. FastAPI sert l'API, les médias et le client compilé. React présente les projections et Phaser réalise le rendu. La sauvegarde principale passe par `GameService`, en mémoire ou fichier.

```mermaid
flowchart TB
    C["Navigateur : React et Phaser"] -->|"REST JSON et Bearer"| A["FastAPI /api/v1"]
    A --> S["GameService : version, verrou, sauvegarde"]
    S --> K["Campaign et REGISTRY"]
    K --> P["Paquets purs F01, F02, F05 à F08"]
    K --> W["Floor3Game et Floor4Game"]
    W --> T["CampaignService social"]
    T --> L["Adaptateur LLM facultatif"]
    T --> I["Dépôt mémoire injecté"]
    S --> M["MemoryStore ou FileStore"]
    C --> F["frontend/dist et médias locaux"]
```

**Figure 1 — Architecture effective ; PostgreSQL et WebSocket ne sont pas raccordés au service principal.**

### 2.2 Architecture détaillée du backend

Les routes traduisent HTTP vers le service. `GameService` contrôle accès, versions et sauvegarde. `Campaign` choisit l'étage ; `REGISTRY` fournit projection et transition. Les paquets contiennent états, règles, politiques et narration. Les adaptateurs isolent stockage et LLM. Ce découpage reste hétérogène : F03/F04 partagent un service social, contrairement aux autres moteurs autonomes.

### 2.3 Architecture détaillée du frontend

`Game.tsx` choisit l'écran selon l'étage. F01, F02 et F05 à F08 utilisent `RoomScene` et `useRoom`. F03/F04 utilisent `social/MapScene.tsx`. Les deux intégrations partagent le client API mais pas tout le mouvement ni les animations.

### 2.4 Communication entre les différentes couches

La création renvoie `game_id`, `session_token`, `events` et `state`. Les commandes renvoient événements et état, sans acquittement asynchrone. `expected_state_version` protège contre une intention issue d'une vue périmée. Les phrases connues des catalogues deviennent `{fr, en, ar}` à la frontière HTTP ; les identifiants restent des chaînes.

### 2.5 Conception de la base de données

La campagne persiste `SavedGame`, journal d'actions et de propositions LLM. La tranche sociale autonome dispose d'un `PostgresRepository` stockant un instantané dans `games.snapshot`, sous `payload`. Le DDL de conception contient neuf tables ; leur présence ne signifie pas leur exploitation par l'application principale.

### 2.6 Modèle conceptuel de données (MCD)

Une partie possède rôle humain, graine et actions ordonnées. Certains numéros de version possèdent des propositions LLM. Le jeton est représenté au stockage par son empreinte. Les entités suivantes sont imbriquées dans un document JSON, non dans des tables séparées.

```mermaid
erDiagram
    PARTIE ||--o{ ACTION : contient
    ACTION ||--o| ENREGISTREMENT_LLM : associe
    ENREGISTREMENT_LLM ||--o{ PROPOSITION : conserve
    PARTIE {
        string game_id
        string token_hash
        string player
        int seed
    }
    ACTION {
        int version_implicite
        json intention
    }
    PROPOSITION {
        string cle_etage_acteur
        json contenu
    }
```

**Figure 2 — MCD analytique de la sauvegarde réelle.**

### 2.7 Modèle logique de données (MLD)

Le MLD cible comprend `games`, `game_sessions`, `turn_jobs`, `llm_attempts`, `turn_decisions`, `events`, `public_events`, `memory_summaries` et `snapshots`. Des contraintes assurent cohérence des versions et unicité d'une clé d'idempotence par partie. L'annexe B détaille clés et relations, en distinguant ce modèle cible de l'usage effectif limité à `games` dans le dépôt social.

### 2.8 Diagrammes UML

Mermaid ne fournit pas une notation complète native des cas d'utilisation UML. La figure suivante est une représentation fonctionnelle simplifiée.

```mermaid
flowchart LR
    J["Joueur"] --> C(["Créer"])
    J --> V(["Consulter ou reprendre"])
    J --> A(["Choisir une action"])
    J --> N(["Négocier F03/F04"])
    J --> E(["Passer à l'étage suivant"])
    A --> R(["Valider et résoudre"])
    N --> R
    P["Agents"] --> R
    L["LLM facultatif"] --> P
    R --> S(["Sauvegarder et projeter"])
```

**Figure 3 — Cas d'utilisation réalisés.**

```mermaid
classDiagram
    class GameStore {
        <<Protocol>>
        load(game_id)
        save(saved)
    }
    class GameService {
        create(player, seed)
        view(game_id, token)
        play(game_id, token, action, expected_version)
    }
    class Campaign {
        play(action)
        view()
        replay_decisions(record)
        take_decisions()
    }
    class FloorGame {
        <<Protocol>>
        number
        finished
        version
        start()
        play(action)
    }
    class FloorEntry {
        view
        can_leave
        enter_next
        accepts_intents
        auto_advance
    }
    GameStore <|.. MemoryStore
    GameStore <|.. FileStore
    GameService --> GameStore
    GameService --> Campaign
    Campaign --> FloorGame
    Campaign --> FloorEntry
    FloorGame <|.. FloorOneGame
    FloorGame <|.. Floor3Game
    FloorGame <|.. FloorEightGame
```

**Figure 4 — Classes et protocoles ; trois implémentations représentatives d'étages sont montrées.**

```mermaid
sequenceDiagram
    actor J as Joueur
    participant R as Route FastAPI
    participant S as GameService
    participant M as GameStore
    participant C as Campaign
    J->>R: POST action, version et Bearer
    R->>S: play(...)
    S->>S: Acquérir le verrou global
    S->>M: load(game_id)
    S->>S: Vérifier jeton et cache
    opt Cache absent ou incohérent
        S->>C: Reconstituer par rejeu
    end
    S->>S: Vérifier expected_state_version
    S->>C: play(action)
    C-->>S: Événements
    S->>M: Sauvegarder le journal étendu
    alt Succès
        S-->>R: Événements et projection
        R-->>J: 200, textes localisés
    else Échec d'écriture
        S->>S: Invalider le cache
        R-->>J: 503 UNAVAILABLE
    end
```

**Figure 5 — Séquence d'un tour ; le rejeu n'est pas systématique.**

```mermaid
flowchart TD
    D["Intention"] --> V{"Légale dans l'état initial ?"}
    V -->|Non| X["Refus"]
    V -->|Oui| A["Choix des agents"]
    A --> R["Résolution et événements"]
    R --> F{"Étage terminé ?"}
    F -->|Non| P["Sauvegarde puis projection"]
    F -->|Oui| T{"Transition automatique autorisée ?"}
    T -->|Oui : F03 vers F04| N["Construire l'étage suivant"]
    T -->|Non| B["Bilan et next_floor si autorisé"]
    N --> P
    B --> P
```

**Figure 6 — Activité conceptuelle ; la validation interne varie selon les moteurs.**

### 2.9 Justification des choix architecturaux

Séparer HTTP et règles permet de tester sans serveur. Le registre centralise les transitions. Les ports de stockage permettent des doubles de test. Le journal évite de conserver plusieurs états calculés concurrents, mais exige la stabilité du code de rejeu. Ces avantages sont démontrables ; les discussions historiques exactes motivant chaque choix ne sont pas toutes documentées.

<a id="chapitre-3"></a>
## CHAPITRE 3 : TECHNOLOGIES ET OUTILS

### 3.1 Langages de programmation

Python 3.13 porte domaine, API et tests ; ses dataclasses, protocoles et gestionnaires de contexte sont effectivement employés [R1]. TypeScript organise le client, CSS sa présentation et SQL le dépôt PostgreSQL. YAML et JSON décrivent configurations documentaires, contrats et échanges.

### 3.2 Technologies backend

Le framework réellement importé est **FastAPI**. Uvicorn exécute l'application ASGI et Pydantic valide les entrées. La bibliothèque standard assure règles, fichiers, verrous et appels LLM via `urllib.request`. La présence de SQLAlchemy parmi les dépendances n'implique pas un ORM actif.

**Tableau 3 — Versions des manifestes et usage**

| Technologie | Version déclarée | Usage vérifié |
|---|---|---|
| Python | `>=3.13,<3.14` | Backend |
| FastAPI / Uvicorn | 0.168.4 / 0.58.0 | API / ASGI |
| Pydantic | 2.14.4 | Validation |
| pydantic-settings | 2.16.4 | Déclaré ; configuration centrale non réalisée dans le chemin étudié |
| SQLAlchemy / Alembic | 2.1.10 / 1.20.1 | Déclarés ; pas d'ORM actif ni de révisions Alembic |
| psycopg | 3.3.10 | SQL paramétré social |
| pytest / Ruff | 9.2.0 / 0.17.8 | Tests / lint |
| React / Phaser | 19.3.1 / 4.3.0 | Interface / scènes |
| TypeScript / Vite / Vitest | 6.0.3 / 8.4.5 / 5.1.2 | Typage / build / tests |

### 3.3 Technologies frontend

React gère composants et états d'écran ; Phaser gère les scènes [R9, R10]. Vite construit le client et TypeScript vérifie les usages statiques, sans valider automatiquement un JSON reçu [R11].

### 3.4 Systèmes de gestion de bases de données

PostgreSQL 17 est la cible et le service Docker disponible. JSONB convient aux instantanés avec contraintes SQL [R7]. SQLite sert aux tests sociaux. La campagne principale utilise effectivement mémoire ou JSON fichier : elle n'est pas encore une application PostgreSQL complète.

### 3.5 Outils de développement et de collaboration

Git, branches de fonctionnalités et GitHub Actions structurent le travail. `AGENTS.md` impose une tâche et une pull request à fichiers disjoints. La Phase R consolide les prototypes ; les phases suivantes prévoient contrats, plateforme et qualification. Les identités et nombres de commits ne mesurent pas fidèlement l'effort individuel.

Les dépendances sont verrouillées dans `requirements.lock` avec empreintes et `package-lock.json`. Ruff, ESLint, TypeScript, pytest et Vitest se complètent. Le README racine décrit encore un squelette vide : c'est une dette documentaire, non l'état réel de l'application.

### 3.6 Comparaison des frameworks Python

La comparaison repose sur les documentations officielles [R2, R4, R5]. Aucun benchmark entre frameworks n'a été exécuté : les performances ci-dessous sont des caractéristiques d'architecture, pas un classement chiffré.

**Tableau 4 — Comparaison critique FastAPI, Django et Flask**

| Critère | FastAPI | Django | Flask |
|---|---|---|---|
| Performance | ASGI adapté aux E/S concurrentes ; code bloquant à maîtriser | ASGI disponible ; comportement des couches et requêtes à mesurer | WSGI par défaut ; capacité liée aux workers |
| Architecture | API typée, composants libres | Framework intégré et applications conventionnées | Microframework, structure choisie par l'équipe |
| Apprentissage | API simples rapides ; typage et concurrence à comprendre | Plus de conventions, nombreux services intégrés | Noyau léger ; assemblage d'extensions ensuite |
| Développement API | Pydantic et OpenAPI intégrés | API possibles ; Django REST Framework est complémentaire | JSON natif ; schémas et OpenAPI à compléter |
| Asynchronisme | Routes sync/async ; ne rend pas `urllib` non bloquant | Vues async et ASGI avec frontières synchrones | Vues async possibles ; contraintes WSGI persistantes |
| Sécurité | Outils et validation, politique applicative à bâtir | Authentification, sessions, CSRF et protections intégrées | Sessions et échappement ; protections complémentaires à intégrer |
| Base de données | Aucun ORM imposé | ORM et migrations intégrés | Aucun ORM imposé |
| Documentation | Tutoriels API et contrats typés | Référence vaste et conventions cohérentes | Noyau bien documenté, extensions séparées |
| Montée en charge | État partagé et coordination nécessaires | Configuration et architecture adaptées nécessaires | Workers et état partagé nécessaires |
| Maintenabilité | Bonne avec modèles explicites ; risque des dictionnaires informels | Conventions fortes | Dépend des conventions d'équipe |
| Adéquation à AXIOME | Domaine pur et client séparé bien adaptés | Intérêt accru pour comptes et administration | Viable, davantage d'assemblage de contrats API |

### 3.7 Justification du framework choisi

FastAPI correspond à une API JSON typée devant un client indépendant. `Depends` fournit service et jeton sans contaminer les règles. Pydantic documente les corps et OpenAPI expose les routes. Django serait avantageux pour un portail centré sur comptes et administration, absents de ce prototype anonyme. Flask suffirait au nombre de routes, mais demanderait davantage d'intégration pour validation et schémas.

Il s'agit d'une **justification technique rétrospective** : FastAPI est imposé dans les règles du dépôt ; aucun procès-verbal de benchmark comparatif n'a été retrouvé. ASGI ne résout ni le verrou global ni les appels bloquants, et le framework ne corrige pas une projection trop large.

### 3.8 Justification des autres choix technologiques

Les dataclasses rendent les états lisibles et `Protocol` facilite les adaptateurs sans héritage imposé. PostgreSQL prépare une persistance transactionnelle ; JSONB conserve la souplesse des instantanés. React/Phaser évitent de créer un moteur graphique complet, au prix de deux cycles de vie à synchroniser. Les versions verrouillées favorisent la reproductibilité, sans remplacer les tests d'exploitation.

<a id="chapitre-4"></a>
## CHAPITRE 4 : RÉALISATION DU BACKEND EN PYTHON

### 4.1 Présentation de l'architecture backend

Le backend reçoit les commandes, orchestre la campagne, résout les règles et construit les vues autorisées. Le navigateur peut proposer une action, jamais imposer son résultat. Masquer un bouton ne protège pas une règle : un appelant peut envoyer directement une requête HTTP.

`create_app()` instancie `GameService`, le place dans `app.state.games`, enregistre routeur et erreurs puis monte les fichiers statiques. La présence de `AXIOME_SAVE_DIR` sélectionne `FileStore` ; sinon `MemoryStore` est utilisé. Le LLM nécessite une activation explicite de campagne et une configuration complète du fournisseur.

L'application secondaire `features/challenges_floors/api.py` expose uniquement la tranche 3–4. Elle possède WebSocket et persistance propres, sans la même protection Bearer. Ses propriétés ne doivent pas être attribuées au serveur principal utilisé par le client complet.

### 4.2 Organisation du projet Python

Le paquet `axiome-backend` utilise une disposition `src/`. Setuptools découvre les paquets dans ce dossier. L'application est importée sous `axiome.main:app`. Le lancement avec `--app-dir backend/src` explicite le chemin ; la CI utilise aussi une installation éditable.

Les tests sont séparés des sources. Les imports relatifs rendent visibles les dépendances internes. La concentration dans `challenges_floors` traduit une consolidation verticale : les futurs domaines `game_lifecycle`, `ai_memory` et `map_movement` ne sont pas des services déjà réalisés sous leurs noms cibles.

### 4.3 Structure des dossiers et responsabilités des modules

**Tableau 5 — Cartographie sous `backend/src/axiome/`**

| Chemin | Responsabilité |
|---|---|
| `main.py` | Composition FastAPI, erreurs, CORS, statiques |
| `features/challenges_floors/session/router.py` | Modèles HTTP, routes, dépendances et localisation |
| `session/service.py` | Accès, version, cache, sauvegarde et rejeu |
| `session/campaign.py` | Étage courant et progression |
| `session/floors.py` | Registre, fabriques et transitions |
| `session/social_floors.py` | Adaptateurs F03/F04 |
| `session/social_service.py` | Session sociale, négociation, décision et projection |
| `session/decision_log.py` | Enregistrement et réinjection des propositions |
| `floor_NN/` | État, règles, politiques, narration et projection |
| `common/`, `common/social/` | Protocoles, événements, textes et objets sociaux |

`Campaign` ne contient pas les règles des coffres ou du marché. Les passages de données sont décrits dans les fonctions `handoff`. Le service social de 687 lignes regroupe encore négociation, coordination et sérialisation ; sa décomposition représente une amélioration de cohésion possible.

### 4.4 Configuration et gestion des dépendances

`pyproject.toml` indique plage Python, versions directes et extras de développement. Le verrou ajoute transitives et empreintes. La CI installe ce verrou avec `--require-hashes`, puis le paquet sans nouvelle résolution. Cette procédure réduit les écarts entre environnements.

La configuration n'est pas centralisée dans une classe `BaseSettings`, malgré la dépendance `pydantic-settings`. `main.py` lit l'environnement du processus. L'adaptateur LLM fusionne un lecteur minimal de `.env` avec cet environnement. Ce lecteur ignore les commentaires et sépare au premier signe égal ; ce n'est pas un interpréteur shell complet.

Le drapeau d'activation LLM principal est lu dans le processus, tandis que les paramètres du fournisseur peuvent provenir du fichier. Une clé présente dans `.env` ne suffit donc pas à activer le LLM de campagne. Une configuration typée au démarrage permettrait aussi de rejeter délais négatifs et limites incohérentes. Aucune valeur de `.env` n'a besoin d'être consultée ou reproduite pour cette analyse.

### 4.5 Présentation du framework Python retenu

`APIRouter` porte le préfixe `/api/v1`. Les corps héritent de `BaseModel` et les paramètres `UUID` sont validés avant l'appel métier. `Annotated` et `Depends` expriment les dépendances au service et au jeton. Le domaine ne connaît pas les objets `Request`.

Les routes sont synchrones (`def`). FastAPI prend en charge leur exécution, mais ne transforme pas `urllib` ou les écritures fichier en opérations non bloquantes [R2]. Le serveur peut accepter des requêtes concurrentes alors que la couche métier les sérialise : ce sont deux propriétés distinctes.

### 4.6 Architecture en couches et séparation des responsabilités

#### 4.6.1 Le contrat structurel FloorGame

Extrait des signatures de `common/floor.py` :

```python
Action = str | dict[str, Any]

class FloorGame(Protocol):
    @property
    def number(self) -> int: ...
    @property
    def finished(self) -> bool: ...
    @property
    def version(self) -> int: ...
    def start(self) -> list[Any]: ...
    def play(self, action: Action) -> list[Any]: ...
```

Un `Protocol` exprime une compatibilité structurelle, sans héritage obligatoire [R1]. Le numéro identifie l'étage, `finished` signale sa clôture, et `version` suit les actions acceptées. `start` fournit l'ouverture et `play` est la frontière de mutation.

Le contrat documentaire futur mentionne `FloorOutcome` et `CampaignCarry`, qui ne sont pas des classes disponibles dans cette réalisation. La projection est portée par l'entrée de registre, pas par le protocole présenté. L'emploi de `Any` facilite l'adaptation historique mais limite la précision statique.

#### 4.6.2 Registre et transitions

`FloorEntry`, dataclass figée, contient `view`, `can_leave`, `enter_next`, `accepts_intents` et `auto_advance`. `REGISTRY` est indexé par classe. La campagne consulte cette entrée sans connaître les règles de chaque étage. Ajouter F09 nécessitera son moteur, sa projection et sa transition, pas une règle de contribution énergétique dans `Campaign`.

Une transition manuelle `next_floor` est une action enregistrée et incrémente la version, mais pas un tour de défi. F03→F04 partage la table sociale et ne nécessite pas de commande supplémentaire. Version d'action, tour global social et tour local sont donc des compteurs distincts : les confondre fausserait les échéances des promesses.

#### 4.6.3 Ports de stockage et limites de l'unification

`GameStore` expose `load` et `save` pour `SavedGame`. Le service peut fonctionner avec mémoire ou fichiers sans modifier les routes. `SessionRepository` offre également deux opérations, mais manipule des instantanés sociaux. Les deux interfaces ne sont pas interchangeables malgré leur similarité : la campagne rejoue des commandes, la tranche sociale recharge un état.

### 4.7 Implémentation de la logique métier

#### 4.7.1 États, phases et configurations

Les réglages des étages récents sont des dataclasses `frozen=True`. Les seuils ne doivent pas changer accidentellement pendant une partie. L'état de jeu reste mutable : inventaires, lectures, ressources et survivants évoluent après validation.

Les paramètres sont généralement recopiés des YAML dans `config.py`, et non chargés dynamiquement. Modifier seulement un YAML ne change pas la règle Python. Ce choix rend les tests indépendants d'un chargement documentaire, mais crée un besoin de contrôle de concordance.

F01 utilise des phases nommées telles que `WRIST`, `DOOR`, `DARK`, `LAST_CALL`, `REVEAL` et `FINISHED`. `legal_actions` choisit les commandes autorisées selon cette phase. Une même chaîne peut ainsi être licite puis devenir interdite sans que l'API change.

#### 4.7.2 Validation et atomicité locale

`FloorOneGame.play` vérifie l'action humaine avant d'incrémenter la version et de déléguer à `_resolve`. Cette résolution collecte aussi les décisions d'agents. Le contrat demande un refus sans mutation, mais une erreur interne après l'incrément ne possède pas les mêmes propriétés qu'une entrée rejetée immédiatement.

Il faut distinguer validation ordinaire, fiabilité des politiques et récupération d'une panne. `GameService` invalide le cache après exception imprévue, mais conserve normalement l'objet sur `IllegalAction`, en supposant qu'il n'a pas changé. Cette hypothèse doit être vérifiée lorsqu'une politique évolue ; les tests réussis ne constituent pas une preuve formelle d'atomicité pour toute extension possible.

F08 donne un exemple plus explicite : toutes les options sont validées sur l'état initial avant la première mutation. Un droit accordé pendant le tour ne rend pas légal un accès simultanément soumis sans droit initial. Cette discipline protège la simultanéité des décisions.

#### 4.7.3 Simultanéité et ordre de résolution

Les paquets purs réunissent les choix avant de les appliquer. F01 résout les essais de coffre avant les transmissions de nouveaux codes : un code communiqué au tour courant ne peut servir qu'au suivant. La règle dépend donc de l'ordre métier, pas de l'ordre d'arrivée des clics.

Dans F03, les choix principaux des agents précèdent `handler.apply_turn`. L'observation LLM n'inclut pas la décision courante du joueur. Toutefois, la fonction auxiliaire `should_pledge_floor3` reçoit `human_choice`. Le rapport ne revendique donc pas une absence universelle de dépendance à cette information pour chaque décision auxiliaire ; ce paramètre mérite un contrôle lors du renforcement de la simultanéité.

#### 4.7.4 Ressources bornées et relations

Les règles bornent l'intégrité à zéro et les pertes de crédits au montant disponible. F07 applique `member.credits -= min(pénalité, member.credits)`, évitant un solde négatif. `Relations.apply` borne les métriques internes. Les achats et dépôts sont validés sur coût, stock et inventaire ; le LLM ne modifie jamais directement un solde.

F01/F02 emploient une confiance symétrique locale, tandis que F03+ utilise `Relations` directionnelles. `floor_02/handoff.py` convertit ces modèles en conservant l'impression qualitative, initialise l'intégrité à 100 et reporte les points comme crédits. Les mémoires, notes et historiques sociaux commencent vides à cette frontière : une mémoire détaillée de tous les dialogues initiaux n'est pas transportée jusqu'au sommet.

### 4.8 Gestion des routes et endpoints API

**Tableau 6 — API du serveur principal**

| Méthode et chemin | Protection | Contrat principal |
|---|---|---|
| `GET /api/v1/health` | Publique | État de réponse du serveur |
| `GET /api/v1/characters` | Publique | Profils localisés |
| `POST /api/v1/games` | Publique | `character_id` ; 201, identifiant, jeton, événements, état |
| `GET /api/v1/games/{game_id}` | Bearer | Projection de partie |
| `POST /api/v1/games/{game_id}/turns` | Bearer | `action`, `expected_state_version` |
| `POST /api/v1/games/{game_id}/plan` | Bearer | `plan`, `expected_state_version` |

Les routes ne contiennent pas les règles de réussite. Elles traduisent exceptions et réponses. `/plan` et `/turns` appellent la même méthode `GameService.play`, respectivement avec dictionnaire ou chaîne, partageant verrou et sauvegarde.

La signature UUID différencie chemin mal formé et partie inconnue. Le modèle de création ne permet pas de fournir graine, rôle supplémentaire ou décisions LLM. Une graine explicite est possible dans la méthode Python pour les tests, pas dans le contrat HTTP de création.

### 4.9 Méthodes HTTP et principes REST

GET sert les lectures et POST les commandes [R13]. La création retourne 201 ; les actions résolues retournent 200. Le domaine reste orienté commandes pour `turns` et `plan`, ce qui convient à la résolution d'un tour.

Le contrôle de version n'est pas une clé d'idempotence : répéter une action acceptée avec l'ancienne version donne un conflit, pas la réponse mémorisée de la première opération. Si la réponse est perdue après sauvegarde, le client peut relire l'état, mais la restitution exacte des événements perdus n'est pas garantie. Le schéma cible prévoit des travaux persistés et clés d'idempotence qui ne sont pas encore raccordés.

### 4.10 Validation et traitement des données

#### 4.10.1 Validation de l'enveloppe HTTP

Extrait de `session/router.py` :

```python
class PlayTurn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    action: str = Field(min_length=1, max_length=40)
    expected_state_version: int = Field(ge=0)
```

Le modèle interdit les champs inconnus, borne l'action et exige une version non négative. `CreateGame` utilise un `Literal` des quatre rôles. Ces contrôles empêchent des champs arbitraires d'atteindre le service.

`extra="forbid"` n'est toutefois pas un mode strict global : Pydantic peut réaliser les conversions prévues par ses types [R3]. Le handler global transforme ses erreurs en 400, plutôt que le 422 standard de FastAPI. Il ne recopie pas la valeur invalide, évitant une nouvelle erreur lors de la sérialisation de certains contenus mal formés.

#### 4.10.2 Validation métier des plans

`PlayPlan.plan` est un `dict[str, Any]`. L'enveloppe seule est validée par Pydantic. `social_floors.py` ajoute listes blanches de clés, types d'intention, sujets et nombre maximal d'actions de marché. La destination doit comporter deux entiers ; une proposition d'énigme, quatre éléments.

Le moteur vérifie ensuite légalité dans l'état courant. Une union Pydantic discriminée par `kind` rendrait OpenAPI plus précis sans remplacer cette seconde vérification. Un détail Python importe : `bool` hérite de `int`, donc `isinstance(v, int)` accepte un booléen ; la validation des coordonnées pourrait être rendue plus explicite.

#### 4.10.3 Sérialisation et traduction

Le routeur convertit les événements dataclass avec `vars`, mais accepte aussi les dictionnaires sociaux. Son commentaire suppose que ces derniers sont déjà filtrés. `_events_to_json` n'est donc pas une barrière universelle de confidentialité : chaque chemin doit garantir le filtrage préalable.

`Translator.localize_all` parcourt chaînes, listes et dictionnaires. Une phrase reconnue devient trilingue ; les identifiants non reconnus restent des chaînes. Le moteur ne connaît que les textes français et leurs paramètres. Une chaîne absente des catalogues n'est pas automatiquement traduite.

### 4.11 Gestion des exceptions et des erreurs

**Tableau 7 — Erreurs publiques du serveur principal**

| Situation | Contrôle | Statut et code |
|---|---|---|
| Corps ou chemin invalide | `RequestValidationError` | 400 `BAD_REQUEST` |
| Bearer absent | `get_token` | 401 `INVALID_SESSION` |
| Partie absente ou jeton erroné | `GameNotFound` | 404 `NOT_FOUND` |
| Version dépassée | `StaleVersion` | 409 `STATE_CONFLICT` |
| Action interdite | `IllegalAction`, `ValueError` | 422 `INVALID_PLAN` |
| Écriture impossible traitée | `SaveFailed` | 503 `UNAVAILABLE` |
| Erreur imprévue | Handler global | 500 `INTERNAL` |

Le format commun est `{"error":{"code":...,"message":...}}`. Les routes principales ne renvoient pas le détail interne d'exception. Cela limite les divulgations et permet au frontend de raisonner sur un code stable.

Si `game.play` échoue de manière imprévue, le service retire l'objet de `_live` : il peut être partiellement muté. La prochaine requête le reconstruit depuis la sauvegarde. Si l'écriture échoue, le cache est également supprimé pour ne pas poursuivre depuis un tour non enregistré.

`_save` ne traduit que les `OSError`. Un fichier JSON illisible ou une incompatibilité de schéma peut donc conduire à une erreur générique. Cette limite appelle un diagnostic de restauration distinct d'une panne d'écriture ordinaire.

### 4.12 Modélisation et gestion de la base de données

#### 4.12.1 Structure de la sauvegarde

`SavedGame` contient `game_id`, `token_hash`, `player`, `seed`, `actions` et `decisions`. La version correspond au nombre d'actions. Les décisions LLM sont associées à la version sous une clé textuelle. Il s'agit d'un **rejeu de commandes**, non d'un système complet stockant tous les événements de domaine.

`MemoryStore` garde les objets sans copie défensive à la lecture. Dans son chemin normal, le service utilise néanmoins `replace` et une nouvelle liste pour écrire le journal augmenté. `FileStore` sérialise la dataclass avec `asdict`.

#### 4.12.2 Écriture fichier et limites de durabilité

Extrait exact de `FileStore.save` :

```python
path = self._path(saved.game_id)
temporary = path.with_suffix(".tmp")
temporary.write_text(json.dumps(asdict(saved)), encoding="utf-8")
temporary.replace(path)
```

Le fichier temporaire est écrit à côté de la destination puis la remplace. `_path` passe par `UUID`, empêchant un identifiant de devenir un chemin arbitraire. Le remplacement réduit le risque de lecture partielle dans le fonctionnement monoprocessus prévu.

Ce n'est pas une garantie absolue contre coupure électrique : aucun `fsync` explicite du fichier ou répertoire n'est présent. Aucun verrou interprocessus ne protège le nom temporaire commun. La sécurité du remplacement ne doit donc pas être confondue avec une sauvegarde transactionnelle distribuée.

#### 4.12.3 Cache et reconstruction

`_open` charge la sauvegarde, vérifie le jeton et consulte `_live`. Une absence de cache ou un désaccord entre version et nombre d'actions déclenche `_replay`. En fonctionnement normal, la campagne vivante est réutilisée : **il n'y a pas de rejeu complet à chaque action**.

Extrait de la boucle de restauration :

```python
game = Campaign(saved.player, saved.seed, game_id=saved.game_id, llm=llm)
for action in saved.actions:
    game.replay_decisions(saved.decisions.get(str(game.version + 1)))
    game.play(action)
    game.take_decisions()
return game
```

La reconstruction dépend du nombre de commandes et du coût des règles. Sa latence n'a pas été mesurée séparément ; aucune durée en millisecondes n'est revendiquée. Des instantanés intermédiaires pourraient être utiles si les historiques deviennent longs.

#### 4.12.4 Compatibilité entre versions

Le journal principal ne porte pas de version explicite du moteur ou du contenu. Modifier une règle ou une politique peut donc changer le rejeu d'une ancienne partie. Le déterminisme suppose des entrées et **un code stable**, non des versions arbitraires.

La tranche sociale possède `payload_version` et refuse un ancien format incompatible. Le DDL cible prévoit versions moteur et contenu. Harmoniser ces garanties est nécessaire avant une conservation longue de sauvegardes réelles.

### 4.13 ORM et interactions avec la base de données

SQLAlchemy et Alembic sont déclarés, mais le dépôt réalisé utilise psycopg directement. Aucun modèle ORM actif n'intervient dans cette sauvegarde. `PostgresRepository` transforme l'identifiant en UUID, enveloppe l'instantané puis exécute une requête paramétrée :

```sql
INSERT INTO games (id, player_role, phase, state_version,
                   engine_version, content_version, snapshot)
VALUES (%s, %s, %s, %s, %s, %s, %s::jsonb)
ON CONFLICT (id) DO UPDATE SET
    phase = EXCLUDED.phase,
    state_version = EXCLUDED.state_version,
    snapshot = EXCLUDED.snapshot
```

Les valeurs sont passées séparément au curseur, évitant la concaténation de contenu utilisateur dans SQL [R8]. L'upsert traite création et remplacement. La connexion est en autocommit ; aucune transaction coordonnant les neuf tables cibles n'est réalisée. Les colonnes moteur et contenu ne sont pas mises à jour dans la branche de conflit, détail à revoir lors d'une évolution de version.

`SqliteRepository` crée une table de test et verrouille sa connexion. `InMemoryRepository` copie les instantanés par aller-retour JSON. La campagne injecte explicitement ce dernier dans `SocialTable` : configurer PostgreSQL ne redirige pas `GameService`.

`migrations/001_postgres_floors34.sql` exige la table officielle `games` puis ajoute un index. Ce script manuel n'est pas une révision Alembic. Le test PostgreSQL n'a pas été exécuté faute de DSN.

### 4.14 Authentification et autorisation

Il n'existe ni compte utilisateur ni mot de passe humain. `secrets.token_urlsafe(32)` crée un jeton à partir de 32 octets aléatoires ; seule son empreinte SHA-256 est enregistrée. `uuid4` génère l'identifiant public. Le jeton est remis une seule fois lors de la création.

Une dépendance extrait le Bearer ; `_open` utilise `hmac.compare_digest` pour vérifier son empreinte. Ce mécanisme concerne un secret aléatoire, pas le stockage d'un mot de passe humain [R1]. Il ne s'agit ni de JWT ni d'OAuth2 complet.

Mauvais jeton et partie absente donnent le même 404. Le client conserve le secret dans `sessionStorage` ; sa perte empêche la reprise. L'expiration et la révocation ne sont pas réalisées dans le service principal, même si `revoked_at` figure au DDL cible.

L'autorisation métier vérifie ensuite phase, personnage actif et droits. Dans F08, un droit de lecture ne signifie pas qu'un dossier a été lu : la projection exige aussi le journal de lecture. Cette distinction entre permission et acte protège le contenu privé.

### 4.15 Mécanismes de sécurité

#### 4.15.1 Entrées, données et accès

Les protections observées sont complémentaires : Pydantic pour l'enveloppe, règles pour les options, paramètres pour SQL, UUID pour les chemins et listes blanches pour les projections. Les propositions LLM sont des données, jamais du code exécuté. Les clés restent côté serveur.

Le jeton n'est pas automatiquement envoyé comme un cookie. Cela change la surface des requêtes intersites, sans supprimer le risque d'un script exécuté dans l'origine : il pourrait lire `sessionStorage`. La maîtrise des scripts et du rendu demeure essentielle [R14].

CORS autorise l'origine exacte de développement `http://127.0.0.1:5173`, GET/POST et les en-têtes requis. CORS est un contrôle du navigateur, non un mécanisme d'autorisation pour tous les clients. Le serveur doit vérifier le jeton indépendamment.

#### 4.15.2 Projections et audiences

F08 n'envoie titres et paragraphes que si le dossier est public ou lu avec un droit encore valide. La condition réelle est :

```python
if d.owner in state.publications or (
    d.owner in state.read_log.get(me, set()) and rules.can_read(state, me, d.owner)
)
```

L'octroi est direct, permanent et non transférable. L'élimination scelle les dossiers non publiés. Les événements annoncent lecture ou publication sans transporter le corps, afin de ne pas le placer dans la file d'animations conservée côté navigateur.

Les audiences sont représentées par listes ou ensembles selon les moteurs. F08 capture l'audience de publication. Une connaissance acquise plus tard ne doit pas élargir l'audience passée. Ce principe nécessite un contrôle de chaque événement, et non seulement du dernier état projeté.

#### 4.15.3 Écart normatif observable

La confidentialité ne peut être déclarée totalement conforme à D08. `CampaignService.public_state` expose `ai_status` avec mode, modèle et compteurs. Les loggers indiquent aussi fournisseur, modèle et catégorie d'erreur. L'absence de prompt dans les journaux n'est donc pas une absence de toute métadonnée LLM.

Les buts de `PROFILE_GOALS` utilisés dans les observations sont par ailleurs des orientations compétitives, non les conditions D01 évaluées. Ces différences sont importantes pour interpréter une interface « IA active » : elle ne prouve ni la confidentialité intégrale ni l'exécution des objectifs individuels normatifs.

#### 4.15.4 Préparation à la production

Le service principal ne réalise pas de limitation de débit, quota LLM persistant ou plafond général de taille de plan équivalent à la cible. HTTPS, sauvegardes hors hôte et politiques d'en-têtes de production ne sont pas déployés par les fichiers présents.

La seconde application F03/F04 expose un WebSocket sans la protection Bearer principale et peut renvoyer `str(exc)` dans un 422. Elle ne doit pas être considérée comme une seconde surface publique déjà durcie. Ces limites sont des observations d'implémentation, non une modification de code dans ce travail documentaire.

### 4.16 Communication entre backend et frontend

`Option` est une dataclass figée : identifiant, libellé, aide, lieu et éventuelle cible. Le client peut déplacer visuellement un sprite vers le lieu avant d'envoyer l'action. Cette approche ne remplace jamais l'autorisation métier côté serveur.

Les événements racontent les conséquences alors que `state` représente l'état officiel déjà résolu. On peut accélérer l'animation sans changer les règles. `playTurn` conserve les événements non animés ; `playPlan` n'effectue pas lui-même la même sauvegarde locale. La reprise visuelle n'est donc pas universellement identique dans tous les chemins.

`Message`, sous-classe de `str`, conserve modèle et paramètres tout en donnant une phrase française immédiatement utilisable. `fill` applique paramètres et accords ; `typeset` règle apostrophes et espaces insécables. Les catalogues réécrivent cette phrase en anglais et arabe. Cette réalisation déterministe évite de publier directement un texte libre produit par le LLM.

### 4.17 Gestion des opérations asynchrones

#### 4.17.1 Verrou et concurrence HTTP

`GameService` possède **un seul verrou pour toutes les parties**. Les lectures et tours l'acquièrent ; un tour le conserve pendant résolution, éventuel LLM et sauvegarde. Cela empêche les mutations concurrentes dans le processus, mais une partie lente peut retarder une autre partie indépendante.

Après acquisition, la version est comparée à `expected_state_version`. Deux commandes issues de la même vue ne sont pas acceptées comme si elles possédaient toutes deux un état initial courant. Plusieurs processus auraient toutefois plusieurs verrous : le contrôle du cache ne devient pas une coordination distribuée.

L'instruction de lancement sans plusieurs workers est donc justifiée. Une évolution pourrait introduire verrous par partie puis écriture transactionnelle conditionnée par version. Elle doit être mesurée, et n'est pas une fonctionnalité déjà présente.

#### 4.17.2 Parallélisation des propositions

La tranche sociale calcule d'abord des choix heuristiques, puis utilise `ThreadPoolExecutor(max_workers=len(deterministic))` si un LLM est actif. Les attentes HTTP se déroulent en parallèle. `pool.map` restitue les résultats dans l'ordre d'entrée ; cela ne transforme pas le traitement en file de tâches persistante.

Les fonctions exécutées dans les threads modifient aussi compteurs et événements d'audit partagés. L'ordre final des décisions ne prouve pas l'ordre déterministe de ces écritures. Une consolidation des résultats dans l'orchestrateur limiterait cette ambiguïté.

L'adaptateur appelle `/chat/completions` avec température nulle, plafond de sortie et timeout configurable, quinze secondes par défaut. Une température nulle n'assure pas un fournisseur parfaitement reproductible. Le timeout HTTP ne constitue pas l'échéance globale persistée D14 incluant attente et récupération.

#### 4.17.3 Extraction JSON, validation et repli

`_extract_json_object` prend la portion entre première accolade ouvrante et dernière fermante puis appelle `json.loads`. Contrairement à son commentaire, il ne parcourt pas plusieurs objets en équilibrant les accolades. Un objet entouré de texte peut fonctionner ; plusieurs objets ou un JSON invalide conduisent au repli.

L'adaptateur renvoie `None` lors d'une erreur réseau ou d'un contenu inexploitable. `propose_choice` vérifie les choix F03 ; F04 emploie `validate_action` contre l'état. La décision déterministe remplace une proposition inutilisable. Aucune sanction ni ressource n'est arbitrée par la réponse externe.

#### 4.17.4 Rejeu des décisions LLM

Extrait exact de `DecisionLog.ask` :

```python
if self._feed is not None:
    return self._feed.get(key)
proposal = call()
self._taken[key] = proposal
return proposal
```

En direct, la proposition est conservée sous une clé d'étage et d'acteur. En reprise, l'enregistrement remplace l'appel réseau puis traverse les mêmes règles. Il peut conserver aussi une proposition absente ou refusée à ce niveau : il ne se limite pas aux décisions finales retenues.

Cette garantie suppose la présence de l'enregistrement. `feed(None)` désactive le rejeu de propositions. Une ancienne sauvegarde sans décisions, rouverte avec un fournisseur désormais actif, n'est donc pas universellement protégée contre un nouvel appel. Le mode de fournisseur devrait faire partie des informations de compatibilité persistées.

```mermaid
flowchart TD
    O["État initial"] --> D["Politique déterministe"]
    O --> P["Observation privée autorisée"]
    P --> J{"Enregistrement disponible ?"}
    J -->|Oui| E["Proposition enregistrée"]
    J -->|Non, LLM actif| L["Appel HTTP et enregistrement"]
    E --> V{"Valide ?"}
    L --> V
    V -->|Oui| R["Choix retenu"]
    V -->|Non| D
    D --> R
    R --> M["Règles Python"]
```

**Figure 7 — Décision externe, validation, repli et réutilisation d'un enregistrement.**

### 4.18 Journalisation et supervision

`axiome.llm` et `axiome.decisions` journalisent catégories d'erreur et sources de décisions. `/health` prouve que l'application répond, pas que le stockage durable ou le fournisseur fonctionne. Les compteurs sociaux ne constituent pas une plateforme de supervision.

Aucune trace distribuée, série de latences ni supervision budgétaire persistante n'est démontrée. Une instrumentation utile mesurerait séparément attente du verrou, décision, résolution, écriture et projection, sans contenu privé. Les codes d'erreur stables fournissent déjà une base à cette observation.

### 4.19 Explication des principales fonctionnalités implémentées

#### 4.19.1 Étages 1 et 2 : information asymétrique

F01 associe chaque bracelet au coffre d'un autre personnage. Montrer un code le rend public ; chuchoter peut transmettre vérité ou mensonge. Adrian peut forcer son coffre. Les essais sont résolus avant les transmissions ; les coffres restant fermés finissent par s'ouvrir pour ne pas rendre le défi suivant insoluble.

La porte combine fragments, verrou, levier, passage et retour. `wrist.py` et `door.py` portent les règles, `engine.py` leur enchaînement. Les chiffres privés ne sont joints aux événements que si le joueur les connaît. Cette filtration locale explique l'importance des tests de projection, plutôt qu'une confiance aveugle dans le routeur.

F02 utilise dossiers, destruction ou restitution, puis dépôt, signature et retrait au bureau d'archiviste. Un vote secret conclut l'épreuve. La durée du bureau varie selon le nombre de survivants. Ces deux niveaux suivent le scénario amélioré plutôt que les handlers YAML ratifiés : leur concordance complète à D12 ne peut être affirmée.

#### 4.19.2 Étage 3 : dilemme et départage

La porte s'ouvre si `min(2, actifs)` choisissent `cooperate` au même tour. `keep_reward` et `abstain` sont les autres choix. Les points locaux comptent les coopérations propres. Sans réussite après cinq tours, un seul actif est éliminé ; une réussite au cinquième tour prime sur l'expiration.

Le départage de `floor_03/rules.py` est explicite :

```python
return min(
    active,
    key=lambda a: (
        state.points.get(a, 0),
        chars[a].integrity,
        chars[a].credits,
        -ROLE_ORDER.index(a),
    ),
)
```

La comparaison lexicographique privilégie le plus petit score, puis l'intégrité la plus faible, puis le moins de crédits, puis le dernier rang stable. Le signe négatif inverse ce dernier départage ; l'omettre changerait la règle. Aucun LLM n'intervient ici.

Une énigme à quatre symboles constitue une voie supplémentaire approuvée. Sa solution n'est pas reproduite. Le moteur indique positions exactes ou déplacées, récompense la réussite et sanctionne une seule fois trois erreurs. Les sujets `offer_clue` et `request_clue` permettent échange et bluff autorisé. Si le joueur survit, la campagne passe automatiquement à F04.

#### 4.19.3 Étage 4 : économie et promesses

Le marché vend cellules, kits, documents et jetons à stocks limités. Les prix sont respectivement trois, quatre, deux et cinq crédits. Le réacteur demande initialement trois cellules en huit tours. Un kit diminue le besoin sans le faire descendre sous une cellule. Le document ne révèle que des faits publics, malgré son nom.

`DEPOSIT_PLEDGE` fixe une échéance au tour global plus deux. À l'échec, les survivants non protégés perdent de l'intégrité avant la sortie de secours. Inventaire et ressources passent à F05. Certaines informations d'inventaire sont représentées dans plusieurs structures ; leur synchronisation constitue une contrainte de maintenance.

#### 4.19.4 Étages 5 et 6 : coordination et rareté

F05 partage le groupe entre deux zones, avec indices croisés et radio. Les activations doivent être séparées d'au plus un tour, ou trois pour un survivant seul. L'expiration à dix tours entraîne une perte de 25 points d'intégrité. Les marqueurs de mensonge alimenteront les preuves du tribunal.

F06 fournit une protection de moins que le nombre d'actifs. On peut attribuer, céder, utiliser un jeton ou financer une unité supplémentaire pour six crédits, une seule fois. Le surpaiement est rejeté entièrement. Une priorité tournante stable traite les demandes simultanées. Après six tours, seuls les non-protégés perdent 35 points d'intégrité. L'ordre métier prévaut ainsi sur l'ordre réseau.

#### 4.19.5 Étage 7 : preuves et scrutin

Les cinq premiers tours permettent la publication de preuves connues ; le sixième accueille le scrutin. Une accusation exige une preuve publique et vise un autre survivant. La majorité absolue est `n // 2 + 1`. Sans majorité, aucune condamnation. La sanction enlève 30 points d'intégrité et au plus trois crédits disponibles.

Le moteur n'émet aucun événement de vote, même privé. Il publie le verdict, pas les bulletins ni leur décompte. Les preuves publiées simultanément sont dédupliquées. Elles proviennent de `f05.lies`, non d'une chaîne d'incitation D07 : une condamnation ne démontre pas l'objectif de manipulation d'Adrian.

#### 4.19.6 Étage 8 : lecture, droits et publication

Quatre stations correspondent à quatre dossiers côté serveur. Les actions sont activer, lire, accorder et publier. La validation sur l'état initial interdit qu'un octroi simultané autorise une lecture initialement illicite, ou qu'une lecture du tour rende immédiatement légale une publication soumise au même tour.

Les activations identiques comptent une seule fois. Trois stations doivent être activées en huit tours ; sinon une pénalité de 20 points d'intégrité s'applique. Seul le propriétaire ayant lu peut publier. La publication conserve version de contenu et audience. La résolution complète avant clôture réduit l'avantage artificiel d'un rang de traitement.

#### 4.19.7 Relations, engagements et mémoire

`Commitment` distingue obligé, bénéficiaire, échéance, sujet, montant et statut : `PENDING`, `FULFILLED`, `VIOLATED`, `CANCELLED`. Une promesse tenue améliore la confiance du bénéficiaire ; une violation affecte défiance et mémoire. Les effets sont directionnels, pas nécessairement symétriques.

`AgentMemory` conserve compteurs, offres et conversations. Les vingt dernières conversations restent en mémoire ; cinq seulement sont intégrées à l'observation LLM, avec inventaire propre, impressions et note privée. Il s'agit d'un historique borné, pas de la mémoire multicouche résumée par LLM prévue dans AI-SPEC.

Une acceptation d'offre crée l'obligation côté serveur. Le navigateur ne peut la supprimer simplement en ne la renvoyant pas au prochain tour. Les refus récents influencent les échanges suivants. Cette continuité sociale est réelle, sans constituer une Alliance D04 persistante.

#### 4.19.8 Mouvement et étages futurs

`apply_movement` borne une destination sur 20×11 et effectue au plus six pas, d'abord selon x puis y. Il émet `MOVEMENT`, mais ne calcule pas d'A* avec murs. Ligne de vue, proximité d'interaction et conflits de destination D10/D11 ne sont pas intégralement appliqués. L'A* visuel de `FloorPlan` ne remplace pas ces règles serveur.

F09 prévoit une contribution énergétique et F10 un vote final liberté/contrôle/révélation. Leurs YAML existent, mais ni paquet jouable ni entrée de registre ne les réalise. Les `objective_handler` des personnages ne sont pas exécutés. Ces éléments demeurent des contrats futurs.

### 4.20 Difficultés techniques rencontrées et solutions adoptées

La coexistence de deux styles d'étage a conduit à la Phase R et aux adaptateurs sociaux. Le risque de divergence au rechargement après LLM a conduit au journal R-08b. Le passage entre modèles relationnels est explicité dans `handoff.py`. Le trilinguisme s'appuie sur `Message` et les catalogues, sans déplacer la logique dans l'interface.

Le code documente aussi un rejet du User-Agent par un fournisseur compatible ; l'adaptateur emploie désormais un identifiant applicatif. Aucun essai payant externe n'a été répété pour le rapport. Ces difficultés sont attestées par commentaires et contrats, pas par un entretien permettant de reconstituer toute la chronologie du groupe.

### 4.21 Analyse critique du backend

**Tableau 8 — Forces et trajectoire d'amélioration**

| Axe | Force | Limite | Proposition |
|---|---|---|---|
| Domaine | Règles séparées du transport | Deux styles et nombreux `Any` | Contrats typés communs |
| Cohérence | Version, verrou, sauvegarde avant réponse | Verrou global et atomicité locale supposée | Verrous par partie et tests d'invariants |
| Reprise | Journal et propositions enregistrées | Version moteur absente du journal principal | Versionnement et migrations |
| Données | Ports et dépôts testables | PostgreSQL non raccordé à la campagne | Dépôt transactionnel principal |
| Confidentialité | Listes blanches et droits sur dossiers | Métadonnées `ai_status` et logs | Aligner projections et contrat D08 |
| IA | Validation et repli | Pas de budget ni échéance persistante | Quotas et mesures globales |
| Produit | Huit étages intégrés | Objectifs, D04, D07, F09/F10 absents | Ratifier puis compléter |

La contribution Python est substantielle. Son principal risque réside dans l'écart entre garanties cibles et garanties effectives, plus que dans le manque de règles locales. Il faut rendre ces garanties explicites et testables avant de multiplier l'infrastructure.

<a id="chapitre-5"></a>
## CHAPITRE 5 : FRONTEND

### 5.1 Présentation du frontend

Le client affiche sélection, étage, dialogues et bilan. `Game.tsx` sélectionne les composants via `view.floor`, sans routeur React dédié. Les issues demeurent serveur.

### 5.2 Technologies et outils utilisés

React/TypeScript structurent l'interface, Phaser le rendu et Vite le build. L'audio existant utilise Web Audio et des fichiers locaux. Les crédits déclarent des ressources CC0 ; leur origine n'a pas fait l'objet d'un audit indépendant de licence.

### 5.3 Organisation du code frontend

Les composants sont répartis par étage. `shared/` regroupe API, langues, scènes, plans, dialogue et audio. `social/MapScene.tsx` reste spécifique à F03/F04, expliquant une partie des différences graphiques.

### 5.4 Structure des interfaces

Carte, personnages, ressources visibles, options et dialogues composent l'écran. Les bilans montrent les conséquences. Les cartes sont des PNG ; les dix cartes Tiled des contrats ne sont pas produites.

### 5.5 Principales fonctionnalités

Le socle gère marche visuelle, file d'animations et affichage progressif des dialogues. La langue change sans requête réseau ; l'arabe utilise RTL et des polices locales. Certaines animations respectent la réduction des mouvements, sans qu'un audit complet d'accessibilité soit démontré.

### 5.6 Communication avec le backend

`shared/server.ts` choisit l'origine courante ou `VITE_API_URL`. `shared/api.ts` centralise les appels sous `/api/v1` et ajoute le Bearer aux opérations protégées.

### 5.7 Gestion des requêtes API

Les commandes transmettent intention et version. `sessionStorage` conserve identifiant et jeton. La file locale d'événements vérifie partie et version à la reprise pour éviter des animations associées à un ancien état.

### 5.8 Gestion des réponses et des erreurs

Les erreurs réseau deviennent `ApiError('OFFLINE', ...)`. Les autres reprennent les codes serveur ; les conflits entraînent une resynchronisation dans les chemins prévus. `body as T` est une assertion statique, pas une validation runtime du JSON : des schémas partagés renforceraient ce contrat.

### 5.9 Ergonomie et expérience utilisateur

Les options serveur rendent les choix compréhensibles. L'animation raconte un état déjà résolu, permettant accélération sans changement de règles. Les impressions remplacent les métriques internes. La perte du jeton doit être expliquée, puisque la session est liée à l'onglet.

### 5.10 Limites et améliorations possibles

Les deux intégrations Phaser doivent converger sur le futur mouvement autoritaire. Des chaînes arabes résiduelles existent dans des erreurs de `Game.tsx`. Le chunk Phaser déclenche un avertissement de taille. Les tests Node ne démontrent ni 60 FPS ni conformité WCAG [R15].

<a id="chapitre-6"></a>
## CHAPITRE 6 : TESTS ET DÉPLOIEMENT

### 6.1 Stratégie de test

Les contrôles combinent règles, scénarios, projections, restauration, API et client. `TEST-PLAN.md` prévoit une qualification plus large ; ses objectifs ne sont pas des résultats déjà acquis.

### 6.2 Tests unitaires

Les tests des étages vérifient phases, pénalités, égalités et actions interdites. Les fichiers de confidentialité de F05 à F08 contrôlent les projections. Les graines et suites d'actions rendent les scénarios reproductibles.

### 6.3 Tests d'intégration

Les scénarios vérifient transitions et données transportées ; les tests de restauration exercent stockage et reconstruction. Mémoire et SQLite isolent la tranche sociale. Le test PostgreSQL conditionné à `AXIOME_TEST_PG_DSN` a été ignoré faute de configuration.

### 6.4 Tests des API

Le client de test FastAPI vérifie création, accès et refus. Il ne qualifie pas un réseau réel ni TLS. Un avertissement Starlette signale la dépréciation du client `httpx` employé ; aucune dépendance n'a été modifiée pour le masquer.

### 6.5 Tests fonctionnels

Les scénarios automatisés couvrent des parcours métier, mais pas dix étages inexistants. Le script navigateur `frontend/tests/browser/floor-rendering.mjs` exige Playwright externe et n'a pas été exécuté dans cette qualification. Les diagrammes du rapport ne sont pas des captures de jeu simulées.

### 6.6 Validation des résultats

**Tableau 9 — Contrôles exécutés lors de l'étude**

| Contrôle | Commande | Résultat |
|---|---|---|
| Backend, depuis `backend/` | `.venv/bin/python -m pytest -q` | 1 536 réussis, 1 ignoré, 1 avertissement, 679 sous-tests ; 47,40 s à la dernière exécution |
| Lint Python, même dossier | `.venv/bin/ruff check .` | Réussi |
| Client, depuis `frontend/` | `npm test` | 18 fichiers, 114 tests réussis ; 1,05 s |
| Lint client | `npm run lint` | Réussi |
| Typage et build | `npm run build` | Réussi ; avertissement taille du chunk Phaser |
| Documentation, racine | `python3 -B AXIOME-docs/validate_docs.py` | 17 schémas, 187 références, 12 exemples, 14 cas négatifs rejetés ; 10 cartes absentes |
| Couverture, mypy, charge, FPS | Non exécutés | Non mesurés |

Les sous-tests ne sont pas additionnés artificiellement au total des tests. Le validateur documentaire n'exécute ni moteur ni PostgreSQL. Les durées observées ne sont pas des SLO applicatifs.

### 6.7 Gestion des erreurs

Les refus et restaurations doivent vérifier l'absence d'ajout au journal et la récupération de l'état accepté. Coupure électrique, corruption de fichier, multi-processus et migration de sauvegarde restent à qualifier spécifiquement.

### 6.8 Configuration de l'environnement

Les manifestes exigent Python 3.13, Node `>=22.22.2 <23` et npm `>=10 <11`. Compose fournit PostgreSQL 17 sur le port local 5433 avec volume nommé. La campagne en mémoire n'exige ni base ni LLM. L'annexe C liste les noms des variables et leurs portées sans valeurs ni secrets.

### 6.9 Procédure d'installation et d'exécution

Depuis un environnement préparé, à la racine :

```bash
npm --prefix frontend run build
backend/.venv/bin/uvicorn axiome.main:app --app-dir backend/src --port 8000
```

Le jeu est servi à `http://127.0.0.1:8000`. Le contrôle `curl http://127.0.0.1:8000/api/v1/health` doit retourner `{"status":"ok"}`. Conserver un seul processus. Sans `AXIOME_SAVE_DIR`, les parties disparaissent à l'arrêt. L'installation complète et le développement Vite sont détaillés en annexe.

### 6.10 Déploiement

Compose ne lance que PostgreSQL. Aucun déploiement complet backend/frontend conteneurisé n'est réalisé. Servir le build local n'est pas une architecture de haute disponibilité.

GitHub Actions exécute Ruff/pytest et lint/build/Vitest. Une recherche de références à certains CDN complète le contrôle client, sans constituer un audit réseau exhaustif. Mypy, couverture et validateur documentaire ne sont pas encore dans la CI.

### 6.11 Sécurité et préparation à la production

Les priorités sont stockage autoritaire, migrations, révocation, sauvegardes hors hôte, restauration et quotas LLM. La seconde API doit partager la politique d'accès ou rester isolée. La qualification doit mesurer attente du verrou, latences, validité brute avant repli, dix parties concurrentes et FPS sur une machine définie.

### 6.12 Bilan des tests

**Tableau 10 — Évaluation des critères du CDC**

| Critère | Bilan |
|---|---|
| Dix étages | Non atteint : huit réalisés |
| Quatre personnages distincts | Identités et politiques réalisées ; objectifs non évalués |
| Actions et déplacements complets | Partiel, D10 et alliances incomplets |
| Plus de 95 % de propositions IA valides | Non mesuré statistiquement |
| Délais, concurrence et 60 FPS | Non qualifiés |
| Alliance, négociation et trahison | Promesses et négociations présentes ; alliance D04 absente |
| Objectifs vérifiés à chaque tour | Non réalisé |
| Reprise identique | Testée pour mécanisme actuel et code stable |
| Communication sans perte | Non démontrée de bout en bout |
| Couverture moteur ≥70 % | Non mesurée |

<a id="conclusion"></a>
## CONCLUSION ET PERSPECTIVES

AXIOME constitue un prototype avancé : huit étages reliés, un client graphique et un backend Python largement testé. Les contributions principales sont la modélisation des règles, la séparation décision/arbitrage, les versions, les projections et le rejeu enrichi des propositions LLM.

La livraison complète n'est pas atteinte. Deux étages, les alliances formelles, l'incitation et l'évaluation des objectifs manquent. PostgreSQL n'est pas raccordé au service principal ; concurrence et délais ne sont pas qualifiés. La projection sociale de métadonnées et le mouvement simplifié montrent aussi qu'une suite réussie ne garantit pas toute la conformité normative.

La trajectoire recommandée est : synchroniser les contrats ; versionner les sauvegardes et aligner confidentialité ; unifier stockage et coordination ; ratifier puis réaliser les règles manquantes ; terminer les étages ; qualifier performance, restauration et accessibilité. Aucun calendrier ferme n'est déductible des ressources documentées.

Sur le plan pédagogique, protocoles, dataclasses, exceptions, validation, SQL paramétré et tests témoignent de compétences concrètes. La qualité du travail tient également à la capacité de reconnaître les limites sans transformer un prototype testé en produit final fictif.

<a id="references"></a>
## BIBLIOGRAPHIE ET ANNEXES

Les références [R1] à [R16] sont détaillées dans [BIBLIOGRAPHIE.md](BIBLIOGRAPHIE.md), avec éditeur, URL et portée. Les principales sources internes sont le CDC, `DECISIONS_APPROVED.md`, `FLOOR-CONTRACT.md`, les modules cités, manifestes, tests et CI à la révision étudiée.

- [Annexe A — API et exemples](ANNEXES.md#annexe-a).
- [Annexe B — Données réelles et schéma cible](ANNEXES.md#annexe-b).
- [Annexe C — Installation, variables et dépannage](ANNEXES.md#annexe-c).
- [Annexe D — Preuves et traçabilité](ANNEXES.md#annexe-d).
- [Annexe E — Glossaire](ANNEXES.md#annexe-e).
- [Diagrammes Mermaid](DIAGRAMMES.md).

Les résultats de tests sont observés. La couverture, PostgreSQL réel, les performances, le parcours complet en navigateur et les contributions individuelles ne sont pas certifiés par cette étude.
