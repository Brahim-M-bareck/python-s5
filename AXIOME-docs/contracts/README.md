# Contrats machine
Révision candidate 1.1, JSON Schema 2020-12. Les exemples sont fictifs, sans token réel. `definitions` contient les types partagés ; `turn-request` référence `turn-plan`, `public-event` référence `player-state`. Résolution locale des `$ref`, pas de téléchargement distant.

`floor-config` sélectionne `handler-settings` selon handler ; le validateur contrôle en plus seuils, références, actions et calendrier de vote. `handler-state` définit les états locaux privés et est sélectionné selon le handler du snapshot. Le schéma canonique n'est pas une implémentation des invariants de jeu.

Le backend futur compile les paramètres autorisés depuis les handlers : id/string non vide, role_id, positive_integer, enum de ressource. Aucun paramètre inattendu ; limites, portée et connaissances revalidées. `map`, `options` et `player-state` décrivent des projections, jamais le Tiled privé complet. Les assets et cartes référencés sont des cibles à créer, pas des fichiers livrés.

`agent-observation` est strictement serveur → décideur, jamais frontend. `service-responses` groupe les réponses création, catalogue, historique, résumé, erreurs et signaux transitoires. `character-profile` valide les quatre YAML privés.

Les décisions [D01–D17](../DECISIONS_A_VALIDER.md) restent en attente. `incitement` et les termes d'engagement sont des propositions de contrat ; leur présence ne ratifie pas leur règle. TALK n'autorise pas la publication directe d'un texte du décideur connaissant les secrets (voir [SECURITY](../docs/SECURITY.md)).
