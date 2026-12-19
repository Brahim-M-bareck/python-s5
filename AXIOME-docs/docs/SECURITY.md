# Frontières de confidentialité

## Projections
Vérité moteur → observation propre à un rôle → contexte décideur. Vérité moteur → projection joueur → REST/WS/assets. Aucun DTO omniscient partagé. Audiences calculées sur l'état de l'événement puis conservées ; une visibilité future ne donne pas rétroactivement un message privé.

Connaissances : type, provenance, vérification, confiance ; croyances potentiellement fausses. Le résumé ne remplace ni faits ni engagements ni preuves. `world_facts`, connaissances d'autrui et métadonnées LLM sont absents de PlayerState.

## Dialogue : D08/D09 bloquantes
Un décideur connaissant des secrets ne peut publier directement une chaîne libre parce qu'elle satisfait JSON Schema. `TurnPlan` est une intention non fiable, pas un événement public. `message.received` provient uniquement d'un pipeline de publication autorisé.

Recommandation sous confidentialité stricte : réalisation textuelle déterministe d'intentions et faits publiables, avec expressions de bluff prévues par les règles. Un générateur distinct privé de secrets interdits réduit l'exposition mais ne garantit pas l'absence d'inférence. Les choix de cette frontière ne sont pas encore ratifiés.

TALK conserve le champ message existant pour ne pas supprimer silencieusement le dialogue libre. Son transfert direct depuis le décideur vers le journal public est interdit dans la conception ; sa transformation reste bloquée par D09. Textes du joueur : données, jamais instructions privilégiées ; rendu échappé après validation de portée/taille.

Mots-clés, prompt « ne divulgue pas » ou second LLM ne prouvent pas la confidentialité. Tests par marqueurs de secrets interdits sur sorties, erreurs, logs, assets et caches.

## Session et transport
Jeton opaque aléatoire 256 bits, condensat serveur ; HTTP Bearer, WS premier message sous cinq secondes, aucun replay avant auth, Origin autorisé. Limiter sockets, frames et débit avant/après auth. Révocation : fermer aussi les sockets existants lors du contrôle périodique, délai opérationnel borné à définir.

Stockage navigateur game_id/jeton ; perte irrécupérable MVP (D15). CSP, pas de HTML arbitraire ni scripts tiers non approuvés. Réponses de partie privées, sans cache partagé. Même vérification de session sur map/options/history/summary.

## Fournisseur et rétention
Contexte d'un seul agent, textes nécessaires, jamais clés/jetons/état complet/autres parties. Base URL non configurable par le joueur. Avant production : fournisseur/région, rétention, réutilisation des données, suppression de parties et sauvegardes à approuver D15/D16. Traces privées séparées des logs, accès restreint et durée bornée.

Les objectifs fixes associés aux rôles peuvent être devinés ; aucune garantie contre cette inférence n'est revendiquée.
