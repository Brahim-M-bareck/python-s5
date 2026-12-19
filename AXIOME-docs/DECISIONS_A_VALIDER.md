# Décisions fonctionnelles à valider — révision 1.1

**Statut : proposition, aucune approbation reçue.** Le cahier des charges (CDC) reste normatif. L'audit de la conversation recommande des corrections mais ne les approuve pas. `AUDIT_PREPLAN.md` n'est pas présent dans le dépôt lors de cette révision.

Les configurations existantes sont conservées comme **candidats**, pas comme règles ratifiées. Les lignes « Actuel » ci-dessous décrivent le pré-plan audité avant révision ; les contrats 1.1 préparent des options sans les approuver. `decisions.json` constitue le registre machine des statuts. Toute approbation future doit préciser option retenue, auteur habilité, date et référence de décision ; une modification de ce document seule ne vaut pas accord.

## D01 — Victoires, défaites et objectifs individuels
- **Problème / source :** CDC §3.6 ; les objectifs du pré-plan ajoutent sortie, ancienneté d'alliance, contributions et sauvetage. Les exemples du CDC ne sont pas tous des prescriptions définitives, mais ces adaptations changent le jeu.
- **Actuel :** Victor sort avec une alliance active depuis trois tours ; Lena sort sans alliance et contribue sur trois étages ; Adrian sort avec deux destinataires distincts de violations induites non découvertes ; Emma sort après le jalon des quatre au niveau 5 et un sauvetage.
- **Options :** A reprendre les exemples du CDC comme objectifs ; B conserver ces candidats ; C faire définir d'autres prédicats mesurables compatibles avec le CDC.
- **Recommandation :** A comme base de discussion, puis ratification de chaque prédicat ; ne pas imposer à Emma une mise en danger nécessaire pour gagner.
- **Conséquences :** handlers d'objectifs, écrans, simulations et profils dépendent du choix. L'élimination reste une défaite ; un objectif non atteint à la fin reste une défaite.

## D02 — Fin anticipée et ordre des fins
- **Problème / source :** CDC §3.6 exige fin sur élimination du joueur, objectif atteint ou franchissement du dixième étage ; le pré-plan conditionne tous les objectifs à la sortie.
- **Actuel :** aucun gagnant avant la sortie, hors arrêt sur élimination humaine.
- **Options :** A respecter la fin anticipée du CDC ; B demander un amendement autorisant une campagne toujours complète.
- **Recommandation :** A. Le résultat de tous les personnages est évalué sur le même état après résolution ; la priorité en cas d'objectif atteint et d'élimination simultanés doit être explicitement ratifiée.
- **Conséquences :** durée variable et parcours de campagne distinct des parcours de victoire ; le contrat de fin accepte déjà `player_objective`, sans imposer qu'un objectif candidat puisse être atteint tôt.

## D03 — Étage 3, échec et seuil solo
- **Problème / source :** CDC §3.5 fournit un exemple avec élimination du moins bien classé si personne ne coopère après cinq tours ; il ne définit ni points ni tous les cas d'expiration.
- **Actuel :** seuil min(2, actifs), malus collectif 25 INT et secours après cinq tours sans réussite.
- **Options :** A préciser et adopter l'exemple CDC (points, égalités, coopération isolée) ; B ratifier le candidat actuel ; C autre échec explicite.
- **Recommandation :** B pour éviter le blocage solo, sous approbation ; ne pas présenter le malus comme une exigence du CDC.
- **Conséquences :** éliminations, objectifs et scénarios de reprise diffèrent. Valeurs actuelles conservées dans le YAML en attente.

## D04 — Alliance et engagement
- **Problème :** `FULFILLED` ferme actuellement une alliance alors que Victor exige une alliance active à la sortie.
- **Actuel :** un accord mélange relation formelle et obligation ponctuelle.
- **Options :** A conserver ce cycle et redéfinir l'objectif ; B alliance persistante avec engagements séparés.
- **Recommandation :** B. Le modèle documentaire sépare les entités pour représenter les deux options, mais ne choisit pas la durée de vie en gameplay.
- **Conséquences :** migration du contrat social ; UI distincte relation/promesse ; les règles de fermeture restent à approuver.

## D05 — Obligation, durée et acceptation
- **Problème :** débiteur, réciprocité, début de durée et changement d'étage non définis.
- **Actuel :** une AP, offre t, acceptation à partir de t+1, expiration fin t+3 ; durée d'alliance 1–10 tours ; engagement avec `due_turn`.
- **Options :** A obligation explicite unilatérale du proposant ; B obligations réciproques ; C obligations sélectionnées dans l'offre.
- **Recommandation :** C avec obligés et bénéficiaires explicites ; dates absolues en tours globaux, durée à partir de l'acceptation. Une offre impossible à honorer doit être refusée ; le traitement d'un changement d'étage anticipé nécessite décision.
- **Conséquences :** contrats, options et UI exposent les termes complets ; paramètres actuels restent candidats.

## D06 — Trahison et rupture
- **Problème :** distinguer rupture licite, obligation violée et événement observé.
- **Actuel :** rupture avant défi ; une obligation due évitée produit tout de même violation ; élimination ferme sans nouvelle faute.
- **Options :** A toute rupture est trahison ; B seule violation d'une obligation active constitue trahison ; C règles par engagement.
- **Recommandation :** C, avec table d'effets et audiences, sans interpréter le texte libre comme contrat.
- **Conséquences :** confiance, preuves, attribution et victoire dépendent de la règle ; les métriques ne changent que pour les observateurs autorisés.

## D07 — Manipulation et attribution
- **Problème :** un échange suivi d'une rupture ne prouve pas une incitation.
- **Actuel :** `induce_breach_of` dans TRADE et violation ultérieure suffisent à produire l'événement candidat.
- **Options :** A corrélation conventionnelle assumée ; B offre d'incitation explicite, acceptée avec comportement, cible et échéance ; C jugement narratif LLM.
- **Recommandation :** B ; écarter C comme autorité des règles.
- **Conséquences :** proposition structurée et chaîne de références obligatoires ; génération/acquisition/publication des preuves à définir avant le handler d'Adrian.

## D08 — Objectifs secrets et divulgation volontaire
- **Problème / source :** CDC §4.4 interdit l'envoi des mémoires et objectifs secrets des agents au frontend ; le dialogue libre peut les révéler.
- **Actuel :** objectif privé dans le prompt, instruction de ne pas divulguer, filtre limité à la forme.
- **Options :** A secrets strictement non divulguables ; B divulgation volontaire de certains secrets avec amendement explicite ; C objectifs partiellement publics avec révision approuvée.
- **Recommandation :** A en l'absence d'amendement. Ne pas garantir le secret avec un simple prompt ou un détecteur de texte.
- **Conséquences :** la sortie de plan peut rester privée ; tout dialogue visible requiert une frontière de publication séparée. Les rôles fixes peuvent malgré tout permettre des inférences humaines.

## D09 — Dialogues, mensonges et informations partageables
- **Problème :** préserver le bluff sans exposer de données non publiables.
- **Actuel :** TALK libre 1–500 caractères, SHARE_INFORMATION structuré ; canaux proches ou radio niveau 5.
- **Options :** A réalisation textuelle déterministe d'intentions autorisées ; B générateur distinct privé de secrets interdits, avec risque résiduel d'inférence ; C texte libre issu du décideur connaissant les secrets, garantie affaiblie.
- **Recommandation :** A pour la première version sous confidentialité stricte ; B à qualifier ensuite. C incompatible avec une garantie forte sans amendement.
- **Conséquences :** variété littéraire et négociation libre peuvent être réduites : cette recommandation exige accord, elle n'est pas activée par les contrats de transport.

## D10 — Déplacements et collisions
- **Problème / source :** CDC §3.7 demande contrôle clavier/souris et collisions ; le candidat utilise une prévisualisation tactique.
- **Actuel :** 6 MP, 1 AP, confirmation ; traversée des personnages, origines réservées, pas de permutation ; conflit de destination par rotation stable.
- **Options :** A ratifier ce mouvement tactique ; B collisions dynamiques avec résolution des trajectoires ; C autre contrôle direct compatible avec le tour par tour.
- **Recommandation :** A pour la simplicité, avec indication claire d'une intention et non d'un déplacement déjà acquis.
- **Conséquences :** animation, pathfinding, couloirs et ressenti doivent être testés ; pas d'appel LLM par pas.

## D11 — Ressources, actions et rythme social
- **Problème :** les ressources, coûts et portées sont des ajouts de conception ; une AP pour parler réduit le temps de négociation.
- **Actuel :** INT 100, CR 5, 6 MP, 1 AP ; TALK coûte une AP ; portée Manhattan 2 avec visibilité ; dispositifs à 1. Métriques directionnelles initiales 50/50/0/0, variations selon événements décrites dans GDD, également provisoires.
- **Options :** A ratifier le candidat ; B séparer parole et action stratégique ; C modifier budgets/portées après prototype.
- **Recommandation :** tester A sans le ratifier implicitement ; conserver tous les paramètres comme provisoires.
- **Conséquences :** nombre d'appels, longueur de partie, équilibrage et opportunités de trahison.

## D12 — Progression et secours des dix étages
- **Problème :** progression de tous les survivants, absence de retour et secours automatiques ne sont pas entièrement prescrits par le CDC.
- **Actuel :** catalogue de dix défis NARRATIVE/YAML (actions, seuils, votes, stocks, récompenses et pénalités), transition atomique du groupe, secours après pénalité, sans tour de transition ; jusqu'à 70 tours.
- **Options :** A ratifier le catalogue candidat et ses transitions, valeurs d'équilibrage à tester ; B exiger réussite ; C amender explicitement règles et sorties par étage.
- **Recommandation :** A sous validation de l'intérêt ludique et des objectifs individuels.
- **Conséquences :** cartes, seuils selon survivants, durée, ressources et impossibilité de blocage à démontrer.

## D13 — Fin du MVP étage 3
- **Problème :** fin de démonstration distincte d'une victoire de campagne.
- **Actuel :** étage 3 seul, sortie prévue vers le niveau 4 non implémenté.
- **Options :** A écran de bilan technique après résolution ; B zone d'arrivée minimale montrant la persistance inter-étage ; C développer aussi un étage complet.
- **Recommandation :** B ; ne pas émettre `game.finished` ni WON pour la seule fin de démonstration.
- **Conséquences :** petit contenu additionnel, scénario de démonstration explicitement séparé de la campagne ; objectifs globaux restent en attente.

## D14 — Interprétation des délais et reprise après panne
- **Problème :** ACK <1 s ne signifie pas action appliquée <1 s ; crash worker et lease 45 s contredisent un délai universel de 15 s.
- **Actuel :** ACK/lecture p95 <1 s, décisions 15 s, lease 45 s.
- **Options :** A 15 s pour la décision en service disponible, SLO de récupération séparé ; B garantie bout en bout renforcée avec capacité et supervision supplémentaires.
- **Recommandation :** A, sans remplacer silencieusement le CDC. Mesurer aussi action confirmée et tour complet. SLO de panne à approuver après essai.
- **Conséquences :** deadline persistante, contrôle de charge, surveillance ; aucune garantie temporelle pendant indisponibilité DB.

## D15 — Sauvegarde, conservation et anonymat
- **Problème :** absence de perte, effacement et reprise sans compte ne définissent pas RPO/RTO ni récupération d'un jeton perdu.
- **Actuel :** autosave par tour, sauvegarde quotidienne proposée, perte de jeton irrécupérable.
- **Options :** A autosave et récupération par jeton seulement ; B export/récupération supplémentaire ; choix séparé des objectifs de restauration et rétention.
- **Recommandation :** A pour MVP, sauvegardes hors hôte et restauration testée ; approuver explicitement RPO/RTO et durée de conservation avant production.
- **Conséquences :** coût d'exploitation, journaux WAL éventuels, confidentialité fournisseur et sauvegardes. Le CDC n'exige pas explicitement un bouton de sauvegarde manuelle.

## D16 — Conditions de validation et calendrier
- **Problème :** effectif, disponibilité, matériel, modèle et budget inconnus.
- **Actuel :** huit semaines proposées, valeurs de performance non mesurées.
- **Options :** A jalons conditionnels ; B engagement daté après estimation par l'équipe.
- **Recommandation :** A puis B après MVP et inventaire des ressources.
- **Conséquences :** aucune suppression des neuf étages ; machine de référence, quotas, coût maximal et responsables à renseigner.

## D17 — Perception et audiences
- **Problème :** rayon, visibilité et audiences publiques déterminent les connaissances et les fuites indirectes.
- **Actuel :** vision Manhattan 6 avec ligne de vue ; messages privés ; votes du dilemme révélés après résolution ; relations directionnelles internes.
- **Options :** A ratifier ces audiences ; B ajuster rayon, canaux et révélation des votes.
- **Recommandation :** A comme candidat, avec matrice d'audiences par événement et tests de non-divulgation.
- **Conséquences :** projections, animations visibles, cartes découvertes, mémoire et preuves ; les projections ne doivent jamais devenir omniscientes.

## Procédure de ratification
1. Renseigner l'option choisie et sa référence d'approbation dans `decisions.json`.
2. Mettre à jour les règles candidates, contrats et exemples affectés dans la même révision.
3. Revalider tous les artefacts et conserver les anciennes versions nécessaires aux parties.
4. Ne déclarer une conception « prête à implémenter » qu'après résolution des décisions bloquant le périmètre retenu.
