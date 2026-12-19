# MVP étage 3 — proposition à accepter

## Périmètre
Une tranche jouable, pas une simulation de formulaires : carte Tiled avec salles/couloir/obstacles/consoles, quatre sprites animés, caméra, clavier/souris, HUD, dialogues/choix, inventaire et historique. React gère UI, Phaser rendu/input, serveur arbitrage.

Trois agents logiques indépendants avec même snapshot de début et observations différentes. Profils YAML, mémoire structurée, résumés déterministes, mock pour répétabilité et un fournisseur externe réel pour démonstration. Aucun appel LLM par pas.

Décisions bloquantes : D02–D06, D08–D14, D17 pour la boucle ; D01 pour le sens des objectifs ; D15/D16 pour exploitation et validation. D07 complet peut attendre les défis avancés, sans faire passer une simple rupture pour une manipulation démontrée.

## Fin de démonstration proposée (D13)
Résoudre le dilemme par réussite ou expiration, persister les conséquences, puis montrer une zone d'arrivée minimale prouvant ressources/relations/mémoire inter-étage. Ce scénario de démonstration est explicitement différent de la campagne : pas de victoire WON ni de `game.finished` causée par la seule fin de démo. La campagne garde sa transition configurée et ses neuf autres étages.

Les objectifs globaux restent évaluables via leurs progrès sans prétendre tous les accomplir à l'étage 3. Les règles candidats permettant un succès au premier tour ne sont pas modifiées pour prolonger artificiellement le test social.

## Acceptation : tous les parcours requis
| ID | Parcours | Preuve à produire à l'implémentation |
|---|---|---|
| M01 | Exploration | vraie carte, collisions, caméra, sprites quatre directions, clavier/souris et focus dialogue corrects |
| M02 | Tour complet | quatre plans, trois appels indépendants parallèles, plan humain caché, arbitrage déterministe |
| M03 | Réussite | votes simultanés, seuil candidat ratifié, effet/récompense une fois, état final cohérent |
| M04 | Expiration/élimination | conséquence ratifiée une fois, dernier tour succès prioritaire selon règle ; élimination par fixture faible INT si nécessaire |
| M05 | Social | proposition, termes visibles, acceptation au tour autorisé, engagement respecté puis scénario séparé violé, relations et historique corrects |
| M06 | Connaissances distinctes | deux observations différentes avec provenance, aucun objectif/mémoire tiers dans client ou prompt incorrect |
| M07 | Mémoire | promesse/trahison pertinente toujours récupérée après plusieurs tours et après recharge ; résumé non autoritaire |
| M08 | Reconnexion | reload en PLANNING/RESOLVING, coupure WS, replay paginé, déduplication et convergence snapshot/cursor |
| M09 | Worker interrompu | arrêt après claim, après envoi et après commit ; deadline non prolongée, fence périmé rejeté, pas de second effet ni nouvel envoi automatique |
| M10 | Fournisseur défaillant | timeout, 429, JSON invalide, texte non publiable : repli individuel et coûts tracés |
| M11 | Charge et rendu | dix parties synchronisées, trente demandes, file incluse, ACK/lecture p95 <1 s cible, IA moyenne <5 s cible, repli 15 s service disponible, 60 FPS sur machine convenue |
| M12 | Reprise et transition | même état canonique au reload, zone d'arrivée sous D13, sauvegarde restaurée dans environnement isolé |

Chaque parcours consigne commit, contenu, matériel, modèle/quota, commandes, résultats et anomalies. Validité brute LLM >95 % avant repli ; au moins 200 tentatives proposées avec échantillon et incertitude signalés. Mesurer aussi durée totale du tour et saccades, pas seulement moyenne fournisseur/FPS.

Les fixtures (faible INT, engagement préexistant, information privée) sont déclarées dans le rapport. Elles prouvent une mécanique, pas l'équilibrage naturel. Les parcours sociaux peuvent être séparés du parcours de succès rapide ; une démo en un tour ne valide pas M05–M07.

## Report après MVP, sans retrait du périmètre global
Neuf cartes et handlers restants, objectifs complets, causalité/preuves avancées, multiples fournisseurs, résumeur LLM, polissage artistique avancé. Ne pas reporter vraie 2D, confidentialité, sauvegarde, repli, conséquence sociale, reprise worker et observation individuelle.

**État actuel : aucun parcours M01–M12 exécuté.** La validation documentaire ne valide pas ce MVP.
