# Changelog du pré-plan — révision 1.1 candidate

## Références et portée
- CDC : `../docs/Cahier-des-charges-jeu-2d.md`, inchangé.
- Audit : rapport de la conversation ; `AUDIT_PREPLAN.md` absent du dépôt à la révision. Aucun rapport original supprimé ni reconstitué en prétendant qu'il s'agit du fichier fourni.
- Aucun backend, frontend, moteur, handler de jeu ni appel LLM implémenté.
- Aucune recommandation fonctionnelle approuvée ; les valeurs des dix étages et objectifs initiaux sont conservées et marquées candidates. L'ancien ZIP reste inchangé et ne représente pas la révision 1.1.

## Modifications et raisons
| Domaine | Fichiers | Correction / justification |
|---|---|---|
| Arbitrages | DECISIONS_A_VALIDER.md, decisions.json | 17 décisions, options, recommandations, conséquences, aucun accord inventé |
| Autorité des données | docs/CONVENTIONS.md, docs/DATABASE.md, contracts/snapshot* | snapshot canonique, formats/versions distincts, coordination hors gameplay |
| Observations et mémoire | docs/AI-SPEC.md, contracts/agent-observation*, content/characters/* | profils structurés, contexte individuel, provenance, résumé non autoritaire |
| Gameplay candidat | docs/GDD.md, docs/NARRATIVE.md, content/floors/* | statut explicite, références d'arbitrage, conservation des seuils et durées |
| Contrats communs | contracts/definitions.schema.json, turn-request, public-event | références partagées, élimination des duplications de TurnPlan/PlayerState |
| Frontend | docs/API.md, player-state*, map*, options*, service-responses* | état restaurable, objets/portes, options paramétrées, termes sociaux, impressions et mouvements visibles |
| Social | GDD, definitions, turn-plan | entités distinctes, obligés/bénéficiaires, incitement explicite ; sémantique à ratifier D04–D07 |
| Coordination | docs/TDD.md, docs/RUNTIME.md, database/schema.sql | deadline persistante, ACK idempotent, fence, ERROR borné et version de coordination |
| Coûts | RUNTIME, schema.sql | registre de tentatives, réservation, usage et incertitude après crash ; pas de double envoi automatique |
| Confidentialité | docs/SECURITY.md, AI-SPEC | publication distincte du décideur, absence de garantie par simple prompt, D08/D09 bloquantes |
| Sauvegardes | DATABASE | perte hôte distincte de crash, RPO/RTO à approuver, restauration avec versions épinglées |
| MVP et calendrier | docs/MVP.md, docs/ROADMAP.md, TEST-PLAN | douze parcours, fixtures annoncées, neuf étages maintenus, jalons conditionnels |
| Vérifications | validate_docs.py, validate_sql.py, database/check_schema.sql, requirements-docs.txt, handler-settings/state, character-profile | schémas typés, contrôles de références/seuils, cas négatifs et contraintes SQL sur cluster jetable ; pas de simulation du jeu |
| Diagrammes | diagrams/* | flux DB/API, frontière de publication, ERROR/reprise et modèles sociaux distincts |
| Traçabilité | README, ANNEXES, contracts/README, VALIDATION.txt | commandes, résultats exacts et limites de preuve |

## Changements de contrats candidats
La version réseau 1.1 n'est pas compatible structurellement avec les anciens DTO fictifs : PlayerState enrichi, termes sociaux typés, `incitement` remplace `induce_breach_of`, mouvement observable ajouté. Il n'existe aucun service déployé à migrer dans ce dépôt. L'adoption des règles sociales correspondantes reste soumise à approbation.

## Points restant ouverts
Décisions D01–D17, cartes/assets réels, fidélité des agents, stabilité et couverture moteur, concurrence et reprise réelles, fournisseur/quota/budget, RPO/RTO et durée effective. Les contrôles exécutés figurent exclusivement dans VALIDATION.txt. Les tests de jeu du TEST-PLAN/MVP restent à faire après implémentation autorisée.

## Inventaire des fichiers de la révision
Chemins relatifs à AXIOME-docs/. Les rendus de diagrammes sont générés depuis les sources DOT. Comparaison documentaire avec l'archive initiale conservée : 24 ajouts, 50 fichiers modifiés (VALIDATION.txt inclus), aucun fichier initial manquant.

### Ajouts (24)
```text
CHANGELOG_PREPLAN.md
DECISIONS_A_VALIDER.md
decisions.json
requirements-docs.txt
validate_sql.py
database/check_schema.sql
docs/CONVENTIONS.md
docs/MVP.md
docs/RUNTIME.md
docs/SECURITY.md
contracts/agent-observation.example.json
contracts/agent-observation.schema.json
contracts/character-profile.schema.json
contracts/definitions.schema.json
contracts/handler-settings.schema.json
contracts/handler-state.schema.json
contracts/map.example.json
contracts/map.schema.json
contracts/options.example.json
contracts/options.schema.json
contracts/service-responses.example.json
contracts/service-responses.schema.json
contracts/snapshot.example.json
contracts/snapshot.schema.json
```

### Modifications (50)
```text
README.md
VALIDATION.txt
validate_docs.py
database/schema.sql
content/characters/adrian.yaml
content/characters/emma.yaml
content/characters/lena.yaml
content/characters/victor.yaml
content/floors/floor_01.yaml
content/floors/floor_02.yaml
content/floors/floor_03.yaml
content/floors/floor_04.yaml
content/floors/floor_05.yaml
content/floors/floor_06.yaml
content/floors/floor_07.yaml
content/floors/floor_08.yaml
content/floors/floor_09.yaml
content/floors/floor_10.yaml
contracts/README.md
contracts/floor-config.schema.json
contracts/player-state.example.json
contracts/player-state.schema.json
contracts/public-event.schema.json
contracts/turn-plan.schema.json
contracts/turn-request.schema.json
docs/AI-SPEC.md
docs/ANNEXES.md
docs/API.md
docs/DATABASE.md
docs/GDD.md
docs/NARRATIVE.md
docs/ROADMAP.md
docs/TDD.md
docs/TEST-PLAN.md
diagrams/architecture.dot
diagrams/architecture.png
diagrams/architecture.svg
diagrams/classes.dot
diagrams/classes.png
diagrams/classes.svg
diagrams/erd.dot
diagrams/erd.png
diagrams/erd.svg
diagrams/sequence.dot
diagrams/sequence.png
diagrams/sequence.puml
diagrams/sequence.svg
diagrams/states.dot
diagrams/states.png
diagrams/states.svg
```
