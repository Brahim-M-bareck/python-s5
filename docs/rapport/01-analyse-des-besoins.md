# 1. Analyse des besoins

## 1.1. Sources et périmètre

Le document de référence est le [cahier des charges du jeu 2D](../Cahier-des-charges-jeu-2d.md). Il définit les fonctionnalités, les contraintes techniques et les critères d'acceptation. Les [décisions approuvées](../DECISIONS_APPROVED.md) précisent certaines règles, tandis que le dossier `AXIOME-docs/` contient un catalogue d'étages, des contrats de données et une proposition d'architecture. Les maquettes du dossier `design/` constituent des références visuelles ; elles ne suffisent pas à établir une règle de jeu.

La mention « prévu » désigne une exigence ou une conception documentée. « Implémentation actuelle » désigne le code au commit `f73fcd0`. Plusieurs documents décrivent encore un projet non implémenté, alors que quatre étages sont reliés ; inversement, une fonctionnalité documentée sans code correspondant ne peut pas être considérée comme livrée.

## 1.2. Présentation du jeu et des personnages

AXIOME oppose coopération et intérêt personnel. Les épreuves sont communes, mais les personnages poursuivent des buts différents. Une information facilite le passage tout en avantageant celui qui la conserve ; une promesse encourage la coopération, puis devient une source de conflit si elle n'est pas tenue.

Le joueur choisit Victor, Lena, Adrian ou Emma. Les décisions approuvées associent ces personnages aux profils du stratège, du solitaire, du manipulateur et du protecteur. Les objectifs prévus sont respectivement d'atteindre l'étage 10 avec un allié vivant, de l'atteindre seul, de provoquer l'échec de deux alliances sans être découvert et de faire parvenir les quatre personnages à l'étage 5. Certaines définitions nécessaires à ces objectifs restent explicitement en attente dans le registre des décisions.

**Implémentation actuelle.** Les quatre personnages sont sélectionnables et possèdent des comportements distincts dans les moteurs existants. Les politiques déterministes tiennent compte du personnage, de la situation et, selon l'étage, des relations ou des souvenirs. Il n'existe toutefois pas de mécanisme général réalisant tous les objectifs individuels de campagne.

**Prévu.** Les objectifs doivent être évalués à la fin de chaque tour. La partie doit se terminer lorsque le joueur est éliminé, atteint son objectif ou franchit le dernier étage. Les termes encore non ratifiés doivent être précisés avant de présenter ces conditions comme entièrement définies.

## 1.3. Acteurs et responsabilités

Le joueur humain est l'acteur principal. Il commence une partie sans compte utilisateur, choisit un personnage, consulte les informations accessibles et envoie des actions. Il doit pouvoir reprendre sa progression après un rechargement, à condition de conserver les informations de session nécessaires.

Les autres personnages sont des participants internes, contrôlés par des politiques Python sans apprentissage pendant la partie. Le modèle de langage représente en revanche un service extérieur lorsqu'il est activé dans l'application distincte des étages 3–4.

Le moteur applique les règles, l'API transporte les échanges, le frontend présente la partie et le stockage permet sa reprise. Ces responsabilités techniques ne décrivent pas les contributions des membres de l'équipe, qui restent [À COMPLÉTER].

**Figure 1 — Cas d'utilisation principaux et périmètre prévu**

```mermaid
flowchart LR
    J["Joueur anonyme"]
    L["Service LLM externe"]
    subgraph A["Système AXIOME"]
        C(["Créer une partie et choisir un personnage"])
        V(["Consulter la situation autorisée"])
        T(["Jouer et dialoguer"])
        R(["Reprendre une partie"])
        P(["Parcourir les dix étages — prévu"])
        D(["Obtenir une proposition LLM — partiel"])
    end
    J --> C
    J --> V
    J --> T
    J --> R
    J -.-> P
    L -.-> D
```

Ce schéma présente les usages, pas les appels réseau. Le cas LLM concerne l'intégration partielle, non les politiques de la campagne principale.

## 1.4. Règles et progression

Le cahier des charges retient un fonctionnement au tour par tour. Le joueur et les agents prennent des décisions, puis le moteur en détermine les conséquences. Cette organisation évite de faire dépendre les résultats de la vitesse d'animation. Une action interdite doit être refusée, et un personnage éliminé ne doit plus participer aux interactions.

**Implémentation actuelle.** Les moteurs des étages 1 et 2 collectent les choix des agents avant d'appliquer celui du joueur. Les calculs sont effectués en Python ; cette simultanéité logique ne signifie pas que les fonctions sont exécutées en parallèle. Dans l'application distincte 3–4, les propositions LLM peuvent être demandées concurremment.

**Prévu.** Les trois agents doivent décider en parallèle à partir de leurs observations autorisées. La gestion générale des tours doit aussi traiter les délais, les pannes et les reprises sans appliquer deux fois une décision.

### 1.4.1. Défis existants et catalogue prévu

**Implémentation actuelle.** Le premier étage combine l'échange de codes portés aux poignets, l'ouverture de coffres et un passage nécessitant des fragments et un levier. Les promesses de retour ont des conséquences. Le deuxième étage, présenté comme « Les Archives », porte sur des dossiers et des documents à examiner, déposer et signer. Selon l'issue, un vote peut intervenir. Ces règles sont écrites dans `floor_01/` et `floor_02/`.

**Prévu.** Le catalogue approuvé décrit une collecte de fragments au premier étage et une vérification de documents au deuxième. Les mécanismes supplémentaires du code ne doivent pas être présentés comme une transcription exacte de ce catalogue. Leur statut dans le périmètre final reste à confirmer.

**Implémentation actuelle.** Le troisième étage ajoute une énigme de quatre symboles et des échanges d'indices. La résolution de l'énigme ouvre le passage. L'expiration entraîne une perte d'intégrité, sans élimination. Le quatrième étage propose un marché, des achats et une contribution à un réacteur, avec plusieurs ressources et conditions locales de sortie.

**Prévu.** Le cahier des charges décrit au troisième étage un dilemme dans lequel deux coopérations au même tour ouvrent la porte. L'absence de coopération après cinq tours entraîne l'élimination du personnage ayant le moins de points. Les décisions approuvées conservent des définitions en attente pour certains cas. Au quatrième étage, le catalogue prévoit un mécanisme de dépôt d'énergie ; les ajouts locaux sont documentés dans `docs/floors-3-4/LOCAL-RULES.md`, sans ratification générale des écarts.

**Implémentation actuelle.** La campagne s'arrête au périmètre des quatre premiers étages. **Prévu.** Les étages 5 à 10 doivent être jouables, avec leurs défis, leurs transitions et la fin de campagne. Des données de transition vers l'étage 5 ne constituent pas un étage implémenté.

### 1.4.2. Interactions et continuité

Les interactions doivent produire des effets compréhensibles : information reçue, points modifiés, promesse tenue ou relation dégradée. Il faut distinguer les paroles du personnage et les engagements que le moteur sait évaluer.

**Implémentation actuelle.** Des promesses et conséquences sociales existent dans les défis. Le passage 1→2 conserve notamment les points, les relations, les mensonges prouvés et les abandons. L'adaptateur 2→3 conserve les survivants et convertit certaines ressources et relations, mais initialise les mémoires et plusieurs historiques locaux à vide.

**Prévu.** Une gestion cohérente des alliances, propositions, engagements et preuves doit couvrir toute la campagne. Les souvenirs pertinents doivent accompagner les agents d'un étage à l'autre. Une trahison locale ne suffit pas à démontrer l'objectif général de manipulation prévu pour Adrian.

## 1.5. Besoins fonctionnels

### 1.5.1. Créer et reprendre une partie

Le système doit initialiser les personnages et identifier la partie. L'API actuelle retourne un identifiant et un jeton de session. Le navigateur conserve ces informations dans `sessionStorage`, ce qui permet de recharger la page dans la session de l'onglet. La reprise dépend donc de leur conservation ; elle ne doit pas être décrite comme une récupération par compte utilisateur.

**Implémentation actuelle.** La sauvegarde principale conserve le personnage, une graine et les actions acceptées, en mémoire ou dans un fichier JSON selon la configuration. **Prévu.** La persistance doit être intégrée à PostgreSQL et accompagnée de procédures de sauvegarde et de restauration. La présence d'un volume Docker ne prouve pas l'existence d'une sauvegarde externe.

### 1.5.2. Jouer et recevoir les conséquences

Les moteurs proposent les actions selon la phase courante. Le serveur vérifie l'action reçue et la version de l'état : même issue d'un bouton affiché, une demande peut être ancienne ou avoir été modifiée.

**Implémentation actuelle.** Les réponses HTTP contiennent les événements et la nouvelle projection. Un WebSocket existe dans l'application distincte 3–4. **Prévu.** La campagne intégrée doit utiliser les communications REST et WebSocket prévues, avec une reprise fiable après déconnexion et un historique consultable.

### 1.5.3. Se déplacer et comprendre l'interface

**Implémentation actuelle.** Phaser affiche les scènes et anime les personnages. Le déplacement serveur des étages 3–4 limite les pas et maintient les coordonnées dans la grille, avec un chemin simplifié. Les étages 1–2 proposent trois langues ; les étages 3–4 sont en arabe uniquement.

**Prévu.** Le déplacement doit respecter les obstacles et le calcul de chemin autoritaire précisé dans les décisions. Les dialogues doivent être disponibles en français. La présence d'animations ou de traductions supplémentaires ne remplace pas ces exigences.

## 1.6. Besoins non fonctionnels

La fiabilité implique des états cohérents et des actions contrôlées. Le déterminisme facilite la reproduction d'un problème : à code, configuration, graine et actions identiques, une partie utilisant les politiques déterministes doit retrouver le même résultat. Les projections doivent éviter de transmettre les secrets, les souvenirs privés des autres agents et les valeurs internes des relations.

La maintenabilité exige une séparation entre les règles, l'API et les adaptateurs. **Implémentation actuelle.** Les modules séparent plusieurs responsabilités, mais l'essentiel du code est regroupé dans `challenges_floors`, et les règles sont largement configurées en Python. **Prévu.** L'architecture modulaire doit être complétée et les fichiers de configuration des défis doivent permettre les adaptations prévues sans modification inutile du moteur.

Le cahier des charges demande une action simple en moins d'une seconde, une décision d'agent en moins de cinq secondes en moyenne, un repli au plus tard après quinze secondes, au moins dix parties simultanées et un affichage à soixante images par seconde. **Implémentation actuelle.** Des mécanismes de validation et de repli existent, mais ces seuils ne sont pas établis par les vérifications de ce rapport. **Prévu.** Ils nécessitent des mesures sur un environnement décrit, avec un protocole reproductible.

Au commit `f73fcd0`, l'exécution réalisée pendant l'exploration a produit 1 053 tests backend réussis, 679 sous-tests réussis et un test PostgreSQL ignoré, ainsi que 56 tests frontend réussis. **Implémentation actuelle.** Ces résultats attestent les cas exécutés, sans mesure de couverture. **Prévu.** Le critère de couverture d'au moins 70 % du moteur, la qualification du LLM et la validation de bout en bout des dix étages restent à démontrer.

## 1.7. Planification et travail restant

Le cahier des charges organise la réalisation en analyse, conception, backend, agents, frontend, intégration, tests et livraison. Le dossier `docs/phases/` détaille des dépendances entre tâches. Ses statuts ne constituent toutefois pas un tableau d'avancement fiable du code actuel : plusieurs implémentations sont présentes alors que les tâches correspondantes restent indiquées en attente.

L'historique Git fournit des repères : ajout du cahier des charges le 12 décembre 2026, préparation de l'environnement le 21 décembre, commits de moteurs, d'API et d'interfaces les 26–27 décembre, puis intégration des étages 1–4 le 29 décembre. Ces dates indiquent des enregistrements de versions, pas les dates de début de travail ni les durées de réalisation.

La suite du projet doit clarifier les variantes de règles, compléter les étages manquants et les objectifs, puis intégrer persistance et communications à l'échelle de la campagne. La qualification technique doit ensuite établir les résultats attendus. Les responsables, disponibilités, échéances et contributions individuelles demeurent [À COMPLÉTER].
