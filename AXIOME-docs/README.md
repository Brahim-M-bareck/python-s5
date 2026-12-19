# AXIOME — La Tour des Dix Épreuves
Dossier de conception • Révision 1.1 candidate • 19 décembre 2026

**Non ratifié, aucune implémentation du jeu.** Lire [les décisions](DECISIONS_A_VALIDER.md), [les conventions](docs/CONVENTIONS.md) et [le changelog](CHANGELOG_PREPLAN.md). Le CDC dans `../docs/Cahier-des-charges-jeu-2d.md` reste normatif. L'audit utilisé est celui de la conversation : `AUDIT_PREPLAN.md` était absent lors de cette révision. L'ancien ZIP n'est pas la distribution 1.1.

Ce paquet est la référence de conception à soumettre à l'équipe PE. Il n'est ni un jeu livré, ni un rapport de tests exécutés. Source : cahier des charges et décisions de conception de la conversation.

## Lecture et adoption
- **[CDC]** : exigence issue du cahier des charges.
- **[D]** : décision d'architecture ou de gameplay proposée, à ratifier en réunion.
- **[B]** : valeur initiale à équilibrer par simulation et playtest.
- **[V]** : vérification à réaliser. Aucun résultat de performance n'est présumé.

| Document | Domaine |
|---|---|
| [GDD](docs/GDD.md) | Règles et interactions |
| [TDD](docs/TDD.md) | Architecture, moteur et exploitation |
| [AI-SPEC](docs/AI-SPEC.md) | Agents, mémoire, fournisseurs |
| [NARRATIVE](docs/NARRATIVE.md) | Scénario, personnages et dix étages |
| [API](docs/API.md) | REST, WebSocket, contrats |
| [DATABASE](docs/DATABASE.md) | Modèle relationnel et persistance |
| [TEST-PLAN](docs/TEST-PLAN.md) | Tests et critères d'acceptation |
| [ROADMAP](docs/ROADMAP.md) | Planning, tâches et validation |
| [RUNTIME](docs/RUNTIME.md) | Idempotence, jobs, deadline, coûts et reprise |
| [SECURITY](docs/SECURITY.md) | Dialogue et confidentialité |
| [MVP](docs/MVP.md) | Parcours d'acceptation de la tranche jouable |

Annexes : diagrammes Graphviz (.dot, .png et .svg), contrats JSON Schema, exemples, dix YAML, profils et DDL PostgreSQL de conception. Exécution documentaire du SQL et limites : voir [VALIDATION](VALIDATION.txt). Cartes Tiled et assets restent à produire. Les YAML ne sont pas des scripts exécutables. Commandes reproductibles et prérequis : [ANNEXES](docs/ANNEXES.md).

## Ordre de démarrage
1. Ratifier les décisions et le périmètre MVP (étage 3).
2. Figer versions de contenu, contrat de décision, projection des états et protocole de persistance.
3. Développer moteur pur et tests, puis agents Mock, API, UI en parallèle.
4. Intégrer le MVP, ajouter les neuf autres étages et tester avant livraison.
