# API — contrat candidat 1.1

Base `/api/v1`, JSON UTF-8, HTTPS/WSS. `contract_version=1.1` dans les projections ; les commandes conservent leurs schémas spécifiques. Aucun service n'est implémenté. Voir [CONVENTIONS](CONVENTIONS.md), [RUNTIME](RUNTIME.md) et [SECURITY](SECURITY.md).

| Méthode | Route | Réponse |
|---|---|---|
| POST | /games | 201 : game_id, session_token, state ; sélection character_id |
| GET | /characters | profils publics, sans objectifs exacts attribués aux agents |
| GET | /games/{game_id} | PlayerState, phase et résolution courantes |
| POST | /games/{game_id}/turns | 202 : ACK immuable turn_number/job_id/phase |
| GET | /games/{game_id}/options?x=4&y=5 | OptionsResponse avec state_version/destination/options |
| GET | /games/{game_id}/map | MapResponse filtrée, state_version ; pas le Tiled privé brut |
| GET | /games/{game_id}/history?after=0&limit=100 | events, next_cursor, has_more |
| GET | /games/{game_id}/summary | état final autorisé si FINISHED, sinon 409 |
| WS | /games/{game_id}/ws | auth initiale, replay durable puis live |
| GET | /health | liveness ; readiness séparée à documenter à l'implémentation |

Auth Bearer pour toutes ressources de partie. Jeton généré à création et retourné une seule fois, conservé avec game_id dans le navigateur. WS auth initiale sous cinq secondes ; aucun token en URL. Vérifier Origin et session pour toutes les routes. Clés LLM et contenus privés exclusivement serveur.

## Commandes et erreurs
POST tour : expected_state_version, idempotency_key, plan commun humain/agent. Le serveur impose l'acteur. Rejeu même clé/payload : même ACK, même après DONE ; payload différent : 409. Nouvelle intention pendant RESOLVING ou version obsolète : 409 ; plan invalide : 422. Conflit après mouvement : échec métier enregistré, pas modification de l'ACK. Autosave à chaque commit ; aucune route save nécessaire pour couvrir sauvegarde/reprise.

Erreurs : 400 BAD_REQUEST, 401 INVALID_SESSION, 404 NOT_FOUND, 409 STATE_CONFLICT/IDEMPOTENCY_CONFLICT, 422 INVALID_PLAN, 429 RATE_LIMITED avec Retry-After, 503 UNAVAILABLE. Corps fermé `error: {code,message,current_version?}` ; aucun prompt ni secret. Job ERROR : GET reste accessible, résolution générique en erreur ; il n'autorise pas de nouveau tour.

## Projections et carte
PlayerState contient tout ce qui est nécessaire pour reconstruire le HUD après reload : ressources, progression propre, impressions, propositions et termes visibles, alliances/engagements connus, faits, options et carte dynamique. Aucun détail privé d'un autre agent. Les alliances tierces connues utilisent `members`, pas `other_id`.

Le Tiled serveur est orthogonal 32 px : couches terrain/collisions, objets spawn slot 0–3, room, door, exit, interactable. Export public nettoyé : terrain sans secrets ni propriétés privées ; référence immuable `/assets/public/...`. La réponse map fournit dimensions, collisions connues, cellules visibles et objets filtrés. Ne jamais déduire des chemins publics d'une carte privée téléchargée entière. Une découverte ou porte modifiée est restituée dans le prochain PlayerState ; pas de second état de vérité dans Phaser.

Options : paramètres déclarés, valeurs autorisées connues, cible et dispositif ; construites pour la destination proposée, même state_version. Envoi refusé si option illégale ; revalidation après arbitrage. Les dates d'engagement sont globales. Proposition ALLIANCE et TRADE typées ; incitement candidat soumis à D07, pas activation implicite de cette règle.

## Événements et animation
Séquence publique contiguë et propre à la partie du joueur. `movement.resolved` contient seulement segments observables, cases cardinales, apparition/disparition ; ne pas transmettre le chemin caché. Autres types : action.resolved, message.received, relationship.updated, challenge.completed, character.eliminated, floor.changed, game.finished, state.updated.

Chaque mouvement indique map_id/content_version. Au changement d'étage, conserver la scène précédente uniquement pour une animation autorisée puis charger la nouvelle, ou omettre cette animation ; jamais jouer un chemin sur la mauvaise carte. Le store est autoritaire pour l'état reçu, la scène conserve seulement un état de présentation temporaire sans réactiver les commandes.

`state.updated` clôt le lot du tour et référence exactement PlayerState. Pas de delta métier appliqué deux fois. Plusieurs événements ont la même version ; déduplication par séquence, pas par version seule. Snapshot après resync permet de sauter animations anciennes. Signaux non durables turn.started/agents.thinking n'ont pas de séquence ; l'état de résolution est récupérable par GET.

React : HUD/dialogues/erreurs ; Phaser : input, prévisualisation, caméra, sprites ; store partagé : projection, intention, réseau et machine UI synchronisation/planification/envoi/résolution/animation. Pas de positions animées poussées dans React à chaque frame. Focus dialogue désactive les déplacements clavier ; unmount détruit scènes/listeners. Le serveur arbitre, Phaser anime.

## Références des formats
Schémas dans `../contracts/` : create-game (requête), turn-request, turn-plan, turn-ack, player-state, map, options, public-event, ws-auth, service-responses. Les schémas ne prouvent ni non-divulgation ni cohérence métier ; tests de projection et intégration requis.
