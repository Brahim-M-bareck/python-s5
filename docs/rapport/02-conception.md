# 2. Conception

## 2.1. Principes d'architecture

La conception d'AXIOME sépare l'affichage, les règles et la conservation des données. Le navigateur reçoit une représentation de la partie et transmet les intentions du joueur. Le backend possède l'état nécessaire au calcul et détermine les conséquences des actions. Cette séparation permet de conserver une seule autorité sur les règles, indépendamment des animations et des boutons de l'interface.

L'application principale est construite dans `backend/src/axiome/main.py`. La fonction `create_app` instancie FastAPI, choisit un stockage, construit `GameService` et enregistre les routes. Elle configure aussi les réponses d'erreur, les origines autorisées et le service des ressources locales. Si le frontend a été construit, ses fichiers peuvent être servis par cette même application. Il s'agit donc d'une séparation logique entre frontend et backend, sans obligation actuelle d'utiliser deux serveurs en exécution.

**Implémentation actuelle.** La campagne principale utilise les politiques déterministes et un stockage mémoire ou fichiers. Une seconde application FastAPI, définie dans `features/challenges_floors/api.py`, expose directement les étages 3 et 4. Elle possède des communications WebSocket et peut utiliser PostgreSQL et un adaptateur LLM. Le frontend principal importe `Game.tsx`, et non l'ancienne entrée `App.tsx` de cette application distincte.

**Prévu.** La cible documentaire est un monolithe modulaire réunissant une campagne complète, PostgreSQL, REST, WebSocket et une coordination durable des tours. Les composants présents dans l'application distincte ne doivent pas être considérés comme déjà intégrés à cette cible.

**Figure 2 — Architecture actuelle et intégrations partielles**

```mermaid
flowchart TB
    UI["Interface principale React / Phaser"]
    subgraph C["Campagne principale 1–4"]
        API["FastAPI : main.py + session/router.py"]
        GS["GameService + Campaign"]
        E12["Moteurs Python 1–2"]
        AD["Floors34Campaign"]
        ST["MemoryStore ou FileStore"]
    end
    E34["CampaignService + moteurs 3–4"]
    subgraph S["Application distincte 3–4"]
        API34["FastAPI REST + WebSocket : api.py"]
        PG["PostgresRepository — selon configuration"]
        LLM["Adaptateur LLM — selon configuration"]
    end
    UI -->|HTTP / JSON| API
    API --> GS
    GS --> E12
    GS --> AD
    GS --> ST
    AD -->|Mode déterministe en mémoire| E34
    API34 --> E34
    E34 -.-> PG
    E34 -.-> LLM
```

Les liens en pointillés indiquent des intégrations conditionnelles de l'application distincte. Dans la campagne principale, `Floors34Campaign` impose explicitement un dépôt en mémoire et l'absence d'adaptateur LLM ; la sauvegarde de campagne reste prise en charge par `GameService`.

## 2.2. Organisation du backend

L'essentiel de l'implémentation se trouve dans `backend/src/axiome/features/challenges_floors/`. Le sous-dossier `common/` contient les événements, les options, les personnages et les outils communs de relations et de texte. Les dossiers `floor_01/` et `floor_02/` distinguent état, moteur, politiques d'agents, règles particulières, narration et projection. Les étages 3 et 4 sont organisés autour de `floor_03.py`, `floor_04.py`, `models.py`, `agents.py` et d'un service partagé.

Le dossier `session/` relie ces ensembles. `campaign.py` sélectionne le moteur actif et organise la transition. `floors34_adapter.py` traduit l'état de sortie du deuxième étage vers le format attendu par les suivants. `service.py` gère l'accès à la partie et la sauvegarde. `router.py` adapte les requêtes HTTP aux opérations du service.

Cette organisation permet de tester les moteurs sans navigateur et d'injecter un stockage dans le service. Elle montre aussi une limite : deux familles de modèles et de services coexistent. **Implémentation actuelle.** Un adaptateur assure leur compatibilité pour quatre étages. **Prévu.** La modularisation documentée inclut des responsabilités plus générales de cycle de partie, mouvement, relations et mémoire. Les répertoires correspondants existent, mais plusieurs ne contiennent encore qu'un fichier de réservation `.gitkeep`.

## 2.3. Modélisation du domaine

### 2.3.1. États, moteurs et stockage

Les classes d'état décrivent les données nécessaires au déroulement d'un étage. `FloorState` contient, par exemple, la phase, le tour, les points, les codes et l'état de la porte. `FloorTwoState` contient les dossiers, les documents connus, les propositions et les votes. Les moteurs `FloorOneGame` et `FloorTwoGame` utilisent ces données pour déterminer les actions autorisées et résoudre un tour.

Le diagramme suivant retient les classes principales du parcours de campagne. Il omet les classes de dialogue, de document et de configuration afin de rester lisible. `GameStore` est un protocole Python : il décrit les méthodes attendues d'un stockage, sans imposer une classe de base commune à ses implémentations.

**Figure 3 — Classes principales du parcours de campagne**

```mermaid
classDiagram
    class GameService {
        create(player, seed)
        view(game_id, token)
        play(game_id, token, action, expected_version)
    }
    class GameStore {
        <<interface>>
        load(game_id)
        save(saved)
    }
    class MemoryStore
    class FileStore
    class Campaign {
        floor_number
        version
        play(action)
        view()
    }
    class FloorOneGame {
        state
        options()
        play(action)
    }
    class FloorTwoGame {
        state
        options()
        play(action)
    }
    class Floors34Campaign {
        play(plan)
        view()
    }
    GameService --> GameStore : utilise
    GameService --> Campaign : gère
    MemoryStore ..|> GameStore : respecte le protocole
    FileStore ..|> GameStore : respecte le protocole
    Campaign --> FloorOneGame : moteur initial
    Campaign --> FloorTwoGame : moteur suivant
    Campaign --> Floors34Campaign : adaptateur 3–4
```

La relation entre les trois moteurs et `Campaign` est une utilisation, et non un héritage. Le code partage des méthodes de même rôle, mais ne définit pas une classe abstraite commune à ces trois classes. Le diagramme reflète cette situation plutôt que d'inventer une hiérarchie.

### 2.3.2. Relations et informations privées

Les premiers étages représentent la confiance par paire de personnages dans `Bonds`. Les étages 3–4 utilisent `CharacterState` et des relations directionnelles : le jugement d'un personnage sur un autre peut différer du jugement inverse. L'adaptateur de transition convertit les relations du deuxième étage vers ce modèle. Cette conversion est un mécanisme temporaire d'intégration, pas une définition générale du domaine.

Une projection transforme l'état interne en données autorisées pour le joueur. Elle est construite explicitement plutôt que par sérialisation automatique de tout l'état. Les premiers étages utilisent `player_view`, tandis que le service 3–4 possède `public_state`. Les relations chiffrées sont remplacées par des impressions qualitatives. La mémoire d'un autre agent et les indicateurs internes de mensonge ne doivent pas accompagner cette projection.

**Implémentation actuelle.** Des projections et des tests de non-divulgation existent, notamment pour la campagne reliée. **Prévu.** La confidentialité doit être vérifiée sur l'ensemble des événements et des étages selon les règles d'audience. Les tests actuels ne constituent pas un audit exhaustif de tous les chemins de publication et des ressources statiques.

### 2.3.3. Phases d'un défi

Une énumération représente les phases possibles d'un étage. L'étage 2 commence par les dossiers, passe au bureau, puis se termine directement ou après un vote. Les actions disponibles dépendent de cette phase. Une transition modifie donc à la fois les règles applicables et les options présentées au joueur.

**Figure 4 — États principaux du moteur de l'étage 2**

```mermaid
stateDiagram-v2
    [*] --> Dossiers
    Dossiers --> Bureau : Tous les dossiers ont un sort
    Bureau --> Bureau : Le défi continue
    Bureau --> Termine : Succès
    Bureau --> Termine : Échec à deux survivants
    Bureau --> Vote : Échec à trois ou quatre survivants
    Vote --> Termine : Résolution des votes
    Termine --> [*]
```

Ce diagramme correspond au moteur actuel de `floor_02/engine.py`. Il ne représente ni la fin générale de campagne ni les futures règles d'objectifs individuels.

## 2.4. Traitement d'une action

Une requête d'action comporte la version de l'état affiché. Le service vérifie le jeton, charge la partie et compare cette version à la version courante. Une ancienne version produit un conflit plutôt qu'un nouveau tour. Le moteur contrôle ensuite la légalité de l'action, calcule les décisions déterministes des agents et applique les règles. Les événements décrivent les conséquences à présenter.

**Figure 5 — Séquence simplifiée d'une action acceptée**

```mermaid
sequenceDiagram
    participant N as Navigateur
    participant A as Route FastAPI
    participant S as GameService
    participant M as Campaign et moteur
    participant D as GameStore
    N->>A: Action, jeton, version attendue
    A->>A: Validation du corps
    A->>S: play(...)
    S->>D: load(game_id)
    D-->>S: Sauvegarde
    S->>S: Vérifier jeton et version sous verrou
    S->>M: play(action)
    M-->>S: Événements autorisés
    S->>D: save(actions enrichies)
    D-->>S: Écriture réussie
    S->>M: view()
    M-->>S: Projection du joueur
    S-->>A: Événements et état
    A-->>N: Réponse JSON
```

Le schéma illustre le chemin nominal. Si l'écriture échoue avec une erreur de stockage prise en charge, le service retire la partie calculée de son cache. Elle sera reconstruite à partir de la dernière sauvegarde valide. L'API retourne alors une erreur de disponibilité plutôt que de confirmer l'action.

Le verrou de `GameService` est un `threading.Lock` partagé par le service. Il protège les lectures et les tours dans un processus, mais sérialise aussi les opérations de plusieurs parties. **Implémentation actuelle.** Cette protection ne constitue pas une coordination entre plusieurs processus serveur. **Prévu.** La conception documentaire décrit des transactions PostgreSQL, des tâches durables et des contrôles permettant à un worker ancien ou interrompu de ne pas finaliser un tour à tort.

## 2.5. Sauvegarde et base de données

### 2.5.1. Rejeu dans la campagne principale

`SavedGame` conserve l'identifiant, l'empreinte du jeton, le personnage, la graine et la liste des actions acceptées. Lorsqu'une partie doit être reconstruite, `_replay` crée une nouvelle `Campaign` et rejoue cette liste. Le code évite ainsi de sérialiser directement toutes les structures internes des étages.

Cette méthode dépend de la reproductibilité du moteur. La graine seule ne suffit pas si les règles changent ou si les décisions proviennent d'un service externe variable. C'est pourquoi l'adaptateur de campagne des étages 3–4 désactive le LLM. **Implémentation actuelle.** Les sauvegardes principales n'épinglent pas les versions du moteur et du contenu. **Prévu.** La conception documentaire prévoit ces versions afin de maîtriser la compatibilité des parties après une évolution du logiciel.

`MemoryStore` conserve les données dans le processus et les perd à son arrêt. `FileStore` écrit un fichier temporaire puis le remplace à l'emplacement de la sauvegarde. Ce procédé évite d'écrire directement dans le fichier final, mais ne remplace ni une transaction distribuée ni une politique de sauvegarde et de restauration. La variable `AXIOME_SAVE_DIR` permet de sélectionner le stockage fichier au démarrage.

### 2.5.2. PostgreSQL : utilisation partielle et schéma cible

`AXIOME-docs/database/schema.sql` est un schéma de conception. Il définit notamment les parties, les sessions, les tâches de tour, les tentatives LLM, les décisions, les événements et les instantanés. Il ne contient pas une table indépendante pour chaque personnage ou chaque objet : une partie importante de l'état est représentée dans des documents JSONB.

**Implémentation actuelle.** `PostgresRepository` utilise directement Psycopg pour écrire et relire `games.snapshot`. L'écriture est un ajout ou une mise à jour selon l'identifiant. Les autres tables du schéma ne sont pas exploitées par ce dépôt. Le script `001_postgres_floors34.sql` vérifie la présence de `games` et ajoute un index ; il ne crée pas l'ensemble du schéma.

**Prévu.** Le schéma complet doit soutenir une persistance intégrée à la campagne, avec les sessions, la coordination des tours et la reprise des événements. Son existence dans un dossier documentaire ne prouve pas son déploiement ni son utilisation complète.

**Figure 6 — Extrait du schéma relationnel de conception**

```mermaid
erDiagram
    GAMES ||--o| GAME_SESSIONS : possede
    GAMES ||--o{ TURN_JOBS : planifie
    TURN_JOBS ||--o{ TURN_DECISIONS : retient
    GAMES ||--o{ EVENTS : enregistre
    GAMES ||--o{ SNAPSHOTS : conserve
    GAMES {
        uuid id PK
        text player_role
        bigint state_version
        jsonb snapshot
    }
    GAME_SESSIONS {
        uuid game_id PK, FK
        bytea token_hash
    }
    TURN_JOBS {
        uuid id PK
        uuid game_id FK
        text status
    }
    TURN_DECISIONS {
        uuid job_id PK, FK
        text role_id PK
        jsonb retained_plan
    }
    EVENTS {
        uuid game_id PK, FK
        bigint seq PK
        jsonb payload
    }
    SNAPSHOTS {
        uuid game_id PK, FK
        bigint version PK
        jsonb snapshot
    }
```

Seule la table `games` de cet extrait est utilisée par le dépôt PostgreSQL actuel. Les tables de tentatives LLM, de projections publiques d'événements et de résumés de mémoire sont omises du dessin pour en préserver la lisibilité. Les clés étrangères et contraintes du fichier SQL décrivent la cible ; leur présence ne démontre pas une restauration de campagne sur une base réelle.

## 2.6. API REST et contrat de requête

Les routes de la campagne principale sont définies sous `/api/v1`. Elles retournent du JSON et utilisent les services Python pour exécuter les opérations. Le navigateur ne fournit pas l'état complet à accepter : il indique un choix ou une intention.

| Méthode et route | Rôle actuel |
|---|---|
| `GET /api/v1/health` | Vérifier que l'application répond |
| `GET /api/v1/characters` | Lire les profils publics |
| `POST /api/v1/games` | Créer une partie et obtenir son jeton |
| `GET /api/v1/games/{game_id}` | Lire la projection courante |
| `POST /api/v1/games/{game_id}/turns` | Jouer une action ou demander une transition |
| `POST /api/v1/games/{game_id}/plan` | Envoyer une intention structurée des étages 3–4 |

Le jeton est envoyé dans l'en-tête d'autorisation pour les ressources d'une partie. Les erreurs sont traduites en réponses identifiables : requête mal formée, session manquante, partie introuvable, conflit de version, action invalide ou sauvegarde impossible. Cette traduction permet à l'interface de réagir sans recevoir les détails internes du serveur.

Le modèle suivant est extrait de `backend/src/axiome/features/challenges_floors/session/router.py` :

```python
class PlayTurn(BaseModel):
    """Corps d'un tour : l'action choisie et la version affichée au joueur."""

    model_config = ConfigDict(extra="forbid")
    action: str = Field(min_length=1, max_length=40)
    expected_state_version: int = Field(ge=0)
```

La validation porte ici sur la structure. Une chaîne respectant ces limites peut encore être une action illégale dans la phase courante ; cette seconde vérification appartient au moteur.

**Implémentation actuelle.** Le tour est résolu pendant la requête et retourne directement un état avec une réponse de succès HTTP 200. **Prévu.** Le contrat de `AXIOME-docs/docs/API.md` décrit un accusé de réception HTTP 202, une clé d'idempotence et une résolution asynchrone. Il prévoit aussi des routes distinctes pour les options, la carte, l'historique et le résumé. Ces éléments ne doivent pas être attribués à l'API principale actuelle.

## 2.7. Communication WebSocket

Un WebSocket permet au serveur d'envoyer des informations sans attendre une nouvelle requête du navigateur. Dans `api.py`, la route `/games/{session_id}/ws` accepte une connexion et transmet une projection initiale. Après certaines actions, l'application distincte diffuse un message `state.updated` aux connexions enregistrées pour la session.

**Implémentation actuelle.** Ce mécanisme concerne l'application distincte des étages 3–4. Il conserve les connexions en mémoire et ne réalise pas le protocole complet d'authentification et de rejeu durable décrit dans les contrats. Le parcours principal utilise les réponses HTTP et ne monte pas cette route.

**Prévu.** L'intégration complète doit authentifier la connexion, contrôler son origine, filtrer les événements et permettre une resynchronisation après interruption. La seule présence d'un WebSocket ne garantit pas l'absence de perte de message. Le rapport présente donc ce composant comme une réalisation partielle de la communication prévue.
