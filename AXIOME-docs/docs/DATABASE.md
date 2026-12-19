# Persistance PostgreSQL — proposition 1.1

Snapshot JSONB autoritaire + journal immuable, sans duplication d'autorité. Voir [CONVENTIONS](CONVENTIONS.md), [RUNTIME](RUNTIME.md), [schéma](../database/schema.sql). Le DDL est une conception testable sur PostgreSQL isolé, pas une migration de production.

| Table | Rôle |
|---|---|
| games | snapshot, state_version, phase, coordination_version, versions épinglées et curseurs |
| game_sessions | condensat jeton, révocation |
| turn_jobs | intention/ACK, deadline, lease/fence, compteur claims et erreur récupérable |
| llm_attempts | réservation, envoi, résultat provisoire, usage et coût, y compris incertitudes |
| turn_decisions | plans définitivement retenus, source et métadonnées privées |
| events | événements internes avec audience immuable |
| public_events | projection joueur filtrée, séquence contiguë |
| memory_summaries | résumé dérivé par rôle et version, cursor interne filtré |
| snapshots | checkpoints avec format et versions épinglées |

## Invariants et versionnement
Snapshot validé par `snapshot.schema.json` puis invariants du domaine : quatre clés/identités concordantes, douze paires directionnelles distinctes, positions légales, ressources non négatives, références sociales existantes, états de handler validés. `snapshot_schema_version` obligatoire. Le SQL vérifie la présence et les champs de version principaux ; il ne remplace pas Pydantic ni les handlers.

Phase hors snapshot : coordination peut changer sans tour commité. Chaque changement de statut visible augmente `coordination_version`. État courant, événements, décisions et job DONE sont atomiques ; aucune table relationnelle métier modifiée indépendamment du snapshot.

Version de format distincte des versions moteur/contenu/projection. Conserver artefacts historiques et export de configuration avec sauvegardes. Reprise exige versions compatibles ; sinon ERROR explicite. Migration : sauvegarde, validation avant/après, décision explicite si règles modifiées ; aucune mutation silencieuse d'une partie existante. Replay utilise décisions retenues, jamais nouvel appel LLM.

## Sauvegarde et restauration
Objectifs RPO/RTO et rétention : D15 en attente. Ne pas promettre zéro perte avec une sauvegarde quotidienne.

1. Crash processus : atomicité/WAL PostgreSQL ; volume durable pour redémarrage conteneur.
2. Perte hôte/volume : sauvegarde hors hôte, contrôles d'accès, chiffrement, inventaire des versions contenu/moteur et manifeste.
3. Si RPO exige moins qu'une journée : sauvegarde de base et archivage continu des WAL/PITR à qualifier avec budget ; une réplique ne remplace pas une sauvegarde.
4. Restauration isolée : vérifier sauvegarde, restaurer DB + artefacts, appliquer seulement migrations compatibles, démarrer sans envoi LLM ni exposition publique, valider versions/cursors/références, puis reprise contrôlée des jobs.
5. Les leases d'avant incident expirent ; les deadlines ne repartent pas à zéro. Réconcilier tentatives UNKNOWN pour éviter de sous-compter les coûts.
6. Exercice régulier avec mesure de temps et point restauré ; rapport ne contenant pas de secrets.

Le jeton navigateur permet d'accéder à la session restaurée si son condensat existe encore. Rétention/suppression de parties et backups à définir ; aucun nettoyage silencieux de partie active. Les accès DB applicatifs sont minimaux, réseau privé, requêtes paramétrées. Validation SQL documentaire et exercice de restauration d'une vraie partie sont deux preuves différentes.
