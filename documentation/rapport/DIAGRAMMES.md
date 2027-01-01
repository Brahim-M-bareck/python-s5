# AXIOME — Diagrammes d'architecture et UML

Révision étudiée : `edbd7f9`. Ces diagrammes sont construits à partir des modules cités ; ils ne sont pas des captures d'écran. La numérotation correspond à celle du [rapport](RAPPORT_PROJET.md), puis à l'annexe pour le DDL cible.

## 1. Architecture effective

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

Sources : `main.py`, `session/service.py`, `campaign.py`, `floors.py` et `social_floors.py` sous `backend/src/axiome/` et sa fonctionnalité `challenges_floors`.

## 2. Modèle conceptuel de la sauvegarde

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

Source : `SavedGame` et `DecisionLog`. Les entités représentent des éléments imbriqués du document JSON, pas des tables SQL réalisées.

## 3. Cas d'utilisation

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

Source : routeur et services. Mermaid est employé en représentation fonctionnelle simplifiée, sans prétendre reproduire toute la notation UML de cas d'utilisation.

## 4. Classes et protocoles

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

Sources : `common/floor.py`, `session/service.py`, `campaign.py`, `floors.py`. `FloorOutcome` et `CampaignCarry` ne sont pas ajoutés : ce sont des types cibles non réalisés.

## 5. Séquence d'un tour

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

Sources : `GameService.play`, `_open`, `_replay` et routes. Les refus 400/401/404/409/422 sont détaillés dans le rapport ; le diagramme se concentre sur le chemin de résolution et l'échec d'écriture.

## 6. Activité métier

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

Sources : `Campaign.play`, registre et moteurs. Ce schéma résume les responsabilités, sans attribuer un ordre d'instructions universel aux huit implémentations.

## 7. Décision LLM et repli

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

Sources : `social_service._decider`, `llm_adapter.py`, `decision_log.py`. Sans adaptateur actif, le choix local est conservé. Une sauvegarde sans enregistrement ne bénéficie pas automatiquement d'une garantie de rejeu LLM sans réseau.

## 8. Schéma relationnel cible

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

Source : `AXIOME-docs/database/schema.sql`. Les cardinalités décrivent les clés étrangères possibles ; les contraintes métier supplémentaires figurent dans le DDL. Le dépôt social actuel n'exploite que `games` et n'est pas le magasin principal de la campagne.
