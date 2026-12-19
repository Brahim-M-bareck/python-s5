# Annexes — Contrats et configurations

Le dossier révisé contient les contrats, exemples, profils/YAML, DDL et validateurs documentaires. L'ancien ZIP est conservé, mais n'est pas à jour avec la révision 1.1. Les exemples ne constituent pas une API en fonctionnement ; les règles candidates ne sont pas ratifiées.

## Index des contrats
| Fichier | Rôle |
|---|---|
| create-game.schema.json | sélection d'un rôle |
| turn-plan.schema.json | union des actions et destination |
| turn-request.schema.json | idempotence + version + plan |
| turn-ack.schema.json | confirmation asynchrone |
| player-state.schema.json | projection strictement publique au joueur |
| ws-auth.schema.json | authentification/replay WS |
| public-event.schema.json | union d'événements publics durables |
| floor-config.schema.json | structure commune des dix défis |
| definitions.schema.json | types partagés, social et mouvement visible |
| handler-settings.schema.json | paramètres typés des dix handlers candidats |
| handler-state.schema.json | état local privé par handler |
| snapshot.schema.json | snapshot canonique, format versionné |
| agent-observation.schema.json | observation individuelle privée |
| character-profile.schema.json | profils complets candidats |
| map.schema.json / options.schema.json | carte projetée et options paramétrées |
| service-responses.schema.json | création, catalogue, historique, résumé, erreurs, signaux |

## Vérifications reproductibles
Depuis `AXIOME-docs/`, Python 3.10+ proposé (version effectivement utilisée dans VALIDATION.txt). Installer les dépendances documentaires dans un environnement virtuel avec `python3 -m pip install -r requirements-docs.txt`.

```sh
python3 -B validate_docs.py
python3 -B validate_sql.py
```

La seconde commande nécessite les binaires serveur PostgreSQL (`pg_config`, `initdb`, `pg_ctl`, `psql`), un utilisateur non root et un répertoire temporaire accessible. Elle crée un cluster jetable sous `/tmp/opencode`, sans port TCP ni connexion à une base existante, puis l'arrête et le supprime. En cas de prérequis manquant, enregistrer l'échec sans prétendre avoir exécuté le SQL.

Les fixtures JSON sont des exemples structurels, notamment un démarrage de scénario de test à l'étage 3 ; elles ne prétendent pas représenter un parcours de campagne légal. Les fichiers de cartes référencés mais absents sont signalés comme restant à produire, jamais comme validés.

Le premier script vérifie schémas/références/exemples, settings spécifiques, seuils, actions/transitions, profils/décisions et liens locaux. Le second exécute DDL et huit assertions négatives de contraintes, avec rollback des fixtures. Aucun ne valide cartes réelles, règles exécutées, concurrence, LLM ou jouabilité.

Diagrammes : Graphviz `dot -Tsvg diagrams/architecture.dot -o diagrams/architecture.svg` et `dot -Tpng diagrams/architecture.dot -o diagrams/architecture.png` ; même commande pour classes, erd, sequence et states. La source PlantUML sequence.puml est complémentaire ; les rendus publiés proviennent des DOT.

## Exemple de requête de tour

```json
{
  "expected_state_version": 3,
  "idempotency_key": "04bdaa0b-b665-47ad-b5d6-5b0a51ff829f",
  "plan": {
    "movement": {
      "x": 4,
      "y": 5
    },
    "action": {
      "type": "CHALLENGE_ACTION",
      "option_id": "cooperate",
      "params": {}
    }
  }
}
```

## Exemple de configuration : étage 3

```yaml
schema_version: 1
decision_status: PENDING
decision_refs: [D03, D04, D05, D06, D10, D11, D12, D13, D17]
id: floor_03
number: 3
title: Le Dilemme
map_ref: maps/floor_03.json
handler: secret_cooperation
max_turns: 5
balance_status: PROVISIONAL
actions:
- id: cooperate
  label: Coopérer
  action_type: CHALLENGE_ACTION
  params: &id001 {}
- id: keep_reward
  label: Garder la récompense
  action_type: CHALLENGE_ACTION
  params: *id001
settings:
  cooperation_threshold: 2
  adaptive_threshold: min_threshold_active_count
  reward_credits: 2
  reward_once_on_success: true
  reveal_votes_after_resolution: true
success:
  condition: same_turn_cooperation_gte
  threshold: 2
failure:
  condition: timeout
  integrity_loss: 25
  target: all_survivors
transition:
  on_success: next_floor
  on_failure: emergency_exit
```
