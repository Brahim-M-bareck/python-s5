# Conventions normatives de la proposition 1.1

Le CDC prévaut sur cette proposition. `DECISIONS_A_VALIDER.md` distingue règles candidates et règles ratifiées ; le registre `decisions.json` ne contient actuellement aucune approbation. Les contrats 1.1 sont des **contrats de conception candidats**, pas une API déployée. Aucune compatibilité avec un service 1.0 n'est revendiquée.

## Identifiants et versions
- `game_id`, `job_id`, `proposal_id`, `alliance_id`, `commitment_id`, `attempt_id` : UUID.
- `character_id` : victor, lena, adrian, emma ; acteur toujours imposé par la session ou le worker, jamais accepté du LLM.
- `turn_number` et `due_turn` : tours globaux, à partir de 1. `floor_turn` : tour local à partir de 1.
- `state_version` : 0 à création, +1 par résolution commitée. `phase` est uniquement une coordination stockée dans `games`, pas dans le snapshot métier.
- `snapshot_schema_version` : format interne ; `contract_version` : format réseau (1.1) ; `engine_version` et `content_version` : artefacts immuables. `projection_version` : algorithme des observations/publiques.
- `internal_cursor` : séquence des événements internes. `cursor` réseau = `public_cursor` de la projection du joueur, contigu par partie. Un agent utilise `through_seq` interne filtré, jamais communiqué au joueur.
- Les coordonnées sont des cases entières cardinales. Le rendu en pixels n'a aucune autorité. INT devient `integrity`, CR devient `credits` dans les contrats.
- Temps opérationnels : UTC RFC3339 en stockage/transport ; horloge monotone pour attente locale. Aucun temps mural ni UUID aléatoire implicite dans le moteur pur.

## Sources d'autorité
| Donnée | Autorité | Dérivé |
|---|---|---|
| Gameplay courant | `games.snapshot` validé par `snapshot.schema.json` | PlayerState, AgentObservation, options, carte filtrée |
| Coordination | `games.phase`, `turn_jobs` | ACK et état de synchronisation |
| Événements et audiences | `events` immuable | `public_events`, mémoire épisodique |
| Résumé mémoire | journal visible + connaissances structurées | `memory_summaries`, jamais vérité de règles |
| Configuration | pack serveur épinglé et validé | assets publics explicitement exportés |

`characters` est un objet aux quatre clés de rôle, même après élimination. Les alliances, engagements et propositions sont trois collections distinctes. Les connaissances par rôle ne se confondent pas avec `world_facts`, réservé au moteur. Les modifications de croyances sont sourcées ; la vérité serveur n'écrase jamais automatiquement les croyances.

## Contrats et références
JSON Schema draft 2020-12, objets fermés sauf dictionnaires documentés. Les `$ref` relatifs sont résolus uniquement depuis `contracts/`, jamais via réseau. `definitions.schema.json` contient les types partagés. Les schémas `*.example.json` sont fictifs et ne prouvent ni légalité métier ni disponibilité d'un endpoint.

Les paramètres de défis restent une enveloppe commune : chaque handler valide la liste exacte, types, références connues, portée, ressources et phase. Les paramètres publiés sont projetés, sans valeurs secrètes. Les profils sont chargés côté serveur ; seul un catalogue public réduit est exposé.

## Contrat de handler (à implémenter)
`validate_config`, `initialize`, `options`, `validate_action`, `apply_contributions`, `evaluate`, `project`. Chaque méthode reçoit des types du domaine et des données immuables, sans DB/SDK/réseau. Le noyau applique ressources, audiences, relations, objectifs et transitions ; le handler ne commit rien et n'élimine pas directement un acteur.

La résolution produit des événements avec identifiants déterministes injectés/dérivés du tour et de leur index. Les erreurs de concurrence métier sont des résultats d'action, pas des exceptions d'infrastructure. Une nouvelle mécanique peut ajouter un handler versionné ; un simple changement de carte/seuil ne modifie pas le noyau.

## Documents historiques
GDD et NARRATIVE conservent les paramètres de gameplay 1.0 avec les corrections structurelles candidates 1.1. Leur lecture est subordonnée aux décisions D01–D17 ; aucune phrase historique n'annule le CDC. L'ancien ZIP n'est pas régénéré et n'est pas la distribution de cette révision.
