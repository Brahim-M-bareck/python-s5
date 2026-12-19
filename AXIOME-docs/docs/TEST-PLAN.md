# TEST-PLAN — Validation et acceptation

Révision 1.1 : tous les tests de jeu restent à implémenter/exécuter. [MVP](MVP.md) détaille M01–M12 ; [RUNTIME](RUNTIME.md) précise les invariants de reprise. Les règles candidates exigent ratification avant fixation des résultats métier.

Tous les cas ci-dessous sont à exécuter; aucun résultat d'implémentation n'est revendiqué. Fixtures avec agents Mock, grilles minimales et versions de contenu épinglées; tests d'intégration sur vraie PostgreSQL isolée, E2E navigateur avec backend/worker. Couverture moteur ≥70% (lignes, rapport CI; viser aussi branches des fonctions d'arbitrage).

| ID | Niveau | Cas et résultat attendu |
|---|---|---|
| U01 | unit | quatre rôles, ressources initiales, objectif et connaissance isolés |
| U02 | unit | destination hors grille/mur/>6 pas refusée; N,E,S,O stable |
| U03 | unit | collision destination, priorité tournante; aucun double occupant |
| U04 | unit | cible éloignée après mouvement : action échouée sans effet |
| U05 | unit | achat, consommation, transfert insuffisant : aucune valeur négative |
| U06 | unit | acceptation offre tardive/étrangère/expirée refusée |
| U07 | unit | rupture d'accord, preuve et relations appliquées une seule fois |
| U08 | unit | message privé/claim non vérifié ne divulgue pas vérité |
| U09 | unit | objectifs testés à chaque tour; résultat final conforme |
| U10 | unit | seuil succès testé avant timeout; récompense/pénalité unique |
| U11 | unit | élimination joueur termine; agent éliminé ne décide plus |
| U12 | unit | replay mêmes entrées reproduit snapshot et événements |
| A01 | agent | JSON malformé, clé inattendue, action inconnue → fallback |
| A02 | agent | timeout 15s, quota, endpoint indisponible → fallback |
| A03 | agent | trois appels concurrents, contextes isolés, sans plan humain |
| A04 | agent | prompt injection et demandes de secrets → action filtrée/aucun secret |
| A05 | agent | mémoire inter-étage visible, preuve et promesse non perdues |
| I01 | integration | 2 POST simultanés; un seul job; même clé renvoie même ACK |
| I02 | integration | crash avant/après commit, reprise lease; pas de double effet |
| I03 | integration | WS coupé, reconnect replay/dédup puis snapshot convergent |
| I04 | integration | session invalide/ID deviné; accès refusé sans fuite |
| I05 | integration | sauvegarde puis recharge; égalité snapshot canonique |
| I06 | integration | 10 parties concurrentes; aucune contamination |
| I07 | integration | même clé après DONE et version obsolète → même ACK ; JSON canonique identique accepté |
| I08 | integration | réponse tardive ancien fence comptabilisée mais jamais appliquée ; deadline inchangée |
| I09 | integration | erreur permanente → ERROR borné, reprise contrôlée du même job, aucun nouveau tour concurrent |
| I10 | integration | quota global multiworkers et réservations UNKNOWN conservées, pas de double envoi automatique |
| I11 | integration | cursor futur/purgé, coordination plus ancienne et deux onglets : resynchronisation sans régression |
| I12 | integration | restauration DB + artefacts épinglés, état canonique et jobs cohérents, RPO/RTO mesurés |
| A06 | agent | secrets marqueurs absents de toute publication ; dialogue ne bypassant pas D08/D09 |
| E04 | E2E | reload restaure portes/objets/options/propositions/relations ; segments cachés jamais transmis |
| E01 | E2E | création, mouvement, dialogue FR, alliance, trahison, fin |
| E02 | E2E | dix étages résolus; rapport final fidèle, 1–4 survivants |
| E03 | E2E | rechargement navigateur pendant RESOLVING puis état à jour |

## Cas spécifiques aux défis
| ID | Condition à vérifier |
|---|---|
| F01 | trois fragments distincts; doublon/faux rejeté; solo possible |
| F02 | trois vrais vérifiés; leurre, accusation justifiée et privée |
| F03 | deux votes même tour, solo seuil 1; bonus seulement en succès |
| F04 | trois unités déposées, achat stock limité, pas d'énergie dupliquée |
| F05 | fenêtre d'activation 1 tour, solo 3; partition 1–4 survivants |
| F06 | stock n−1, achat d'un supplément, pénalité ciblée, RESCUE |
| F07 | preuve publique requise, majorité absolue, abstention/solo |
| F08 | trois activations distinctes, dossiers privés et permissions |
| F09 | seuil 15n, transformation exacte, INT ≥1 après contribution |
| F10 | pluralité, deuxième vote, égalité et abstention → freedom |

Pour F01–F10 : tests paramétrés sur n=1,2,3,4; succès, dernière action au temps limite, échec, absence de ressources et joueur éliminé. Tester traversabilité sur les cartes Tiled réelles. Simuler 100+ parties mock (proposition initiale) et un échantillon LLM avec budget approuvé; mesurer distribution de survie, taux de réussite par rôle/niveau, durée, alliances/trahisons, coûts; analyser logs autorisés. Les taux de victoire ne sont pas fixés avant playtest.

## Critères mesurables et preuve de livraison
| Exigence CDC | Méthode et seuil |
|---|---|
| action simple <1 s | p95 RTT ACK/lecture <1 s, réseau et machine documentés |
| IA moyenne <5 s | moyenne par tentative, files job/quota incluses ; repli à deadline persistante en service disponible, panne/SLO distinct soumis à D14 |
| validité IA >95 % | validité brute / tentatives totales, avant fallback; au moins 200 tentatives proposées, compte rendu avec n |
| 10 parties | 10 sessions concurrentes 10 tours, vérifier isolation, erreurs, latence et budget |
| fluidité 60 FPS | machine standard définie, profils Chrome/Phaser 60 s dans carte chargée; FPS moyen ≥60 cible, signaler frame drops |
| sauvegarde fidèle | hash snapshot canonique avant/après reprise et test restauration |
| échanges sans perte | déconnexion simulée, messages publics récupérables par journal |
| couverture ≥70 % | pytest-cov moteur, CI bloquante |
| 10 étages | E2E du début à fin, voies normale et secours |
| social / objectifs | U07–U09, E01, vérification des événements associés |

Rapport : commit, version du contenu, matériel, fournisseur/modèle, données, commandes, logs anonymisés, résultats réels, anomalies ouvertes et responsables. Une exigence n'est validée qu'avec preuve, pas par présence dans la documentation.

## Validation documentaire disponible
`python3 -B validate_docs.py` vérifie schémas/références locales, exemples, contrats partagés, configurations typées par handler, profils, décisions, références Markdown et diagrammes. Les cas négatifs documentaires vérifient que champs privés, settings invalides et références incohérentes sont refusés. Ce script ne résout aucun tour et n'appelle aucun fournisseur.

DDL : exécuter sur PostgreSQL isolé avec `ON_ERROR_STOP`, puis assertions de contraintes et rollback de fixtures ; rapport distinct dans VALIDATION.txt. Cela ne prouve ni concurrence de workers, ni sauvegarde d'une vraie partie, ni migrations applicatives.
