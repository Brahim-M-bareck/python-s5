# Jeu 2D de simulation sociale et stratégique basé sur des agents d'intelligence artificielle

**Technologies :** Python / FastAPI (backend), React (frontend), PostgreSQL (base de données)

---

## 1. Présentation du projet

### 1.1. Contexte

Ce projet consiste à développer un jeu vidéo 2D de simulation sociale et stratégique dans lequel quatre personnages évoluent dans un bâtiment de dix étages. Le joueur contrôle l'un des personnages. Les trois autres sont contrôlés par des agents d'intelligence artificielle autonomes.

Chaque personnage possède une personnalité, des principes et des objectifs individuels. Leurs interactions peuvent mener à des alliances, des négociations, des conflits, des manipulations ou des trahisons. Pour progresser, les personnages doivent relever un défi par étage tout en poursuivant leur propre objectif.

### 1.2. Objectif général

Réaliser un jeu 2D interactif, dans le style des jeux 2D classiques, qui combine simulation sociale, prise de décision autonome par IA et résolution de défis.

### 1.3. Objectifs spécifiques

- Offrir un monde 2D où le joueur déplace son personnage et interagit avec les autres.
- Gérer quatre personnages aux profils distincts.
- Développer trois agents IA autonomes dotés d'une mémoire.
- Mettre en place le dialogue, la négociation, l'alliance et la trahison.
- Implémenter dix étages avec un défi chacun.
- Définir les conditions de victoire et de défaite de chaque personnage.
- Sauvegarder et recharger l'état des parties.

---

## 2. Principes de jeu retenus

- **Tour par tour.** À chaque tour, le joueur et les trois agents agissent. Les agents décident en parallèle.
- **Élimination possible.** Un personnage éliminé quitte la partie. Si le joueur est éliminé, la partie se termine avec un résumé.
- **Langue.** Tous les dialogues sont en français.
- **Pas de comptes utilisateurs.** Le joueur joue de façon anonyme. Chaque partie a un identifiant unique, conservé dans le navigateur pour reprendre la partie.

---

## 3. Fonctionnalités

### 3.1. Gestion des parties

- Démarrer une nouvelle partie et initialiser les quatre personnages.
- Sauvegarder et charger l'état d'une partie.
- Gérer la progression étage par étage.
- Terminer la partie lorsque les conditions de fin sont remplies.

### 3.2. Gestion des personnages

Chaque personnage possède :

- un identifiant,
- un nom,
- une personnalité,
- des traits de caractère,
- des principes et motivations,
- des objectifs individuels,
- un état (en jeu, éliminé, gagnant),
- une position sur la carte,
- des relations avec les autres personnages.

Ces caractéristiques influencent leurs décisions.

### 3.3. Agents d'intelligence artificielle

Les trois agents reposent sur un modèle de langage (LLM) appelé via une API externe. Chaque agent est indépendant et doit pouvoir :

- analyser la situation actuelle ;
- décider selon sa personnalité et ses objectifs ;
- se déplacer, dialoguer, négocier, accepter ou refuser des propositions ;
- coopérer, s'opposer, mentir ou trahir ;
- adapter son comportement à l'évolution de la partie.

**Mémoire :** chaque agent conserve les événements et interactions importants. Les anciens échanges sont résumés pour limiter la taille des requêtes envoyées au LLM.

**Fiabilité des agents :**

- Les réponses du LLM sont demandées en JSON et vérifiées par le backend.
- Toute action invalide ou interdite est rejetée et remplacée par une action de repli.
- Si l'API ne répond pas dans le délai prévu, une action par défaut est appliquée.
- Le moteur de jeu reste seul maître des règles : l'IA propose, le moteur valide.
- Les clés d'API sont stockées côté serveur uniquement.

### 3.4. Interactions sociales

Les personnages peuvent dialoguer, échanger des informations, négocier, former et rompre des alliances, coopérer sur les défis, manipuler ou tromper, et trahir. Une interaction a lieu lorsque deux personnages sont proches sur la carte. Les relations évoluent selon les actions et les événements, et sont enregistrées dans l'historique.

### 3.5. Étages et défis

Le bâtiment compte dix étages. Chaque défi est décrit selon une structure commune :

- titre,
- règles,
- actions possibles,
- durée maximale (en tours),
- condition de réussite,
- conséquence de l'échec.

> **Exemple : « Le dilemme de la clé » (étage 3).** Chaque personnage choisit en secret « coopérer » ou « garder la clé ». La porte menant à l'escalier s'ouvre si au moins deux personnages coopèrent pendant le même tour. Si personne ne coopère après 5 tours, le personnage ayant le moins de points est éliminé.

Les défis et les cartes des étages sont définis dans des fichiers de configuration, pour pouvoir en ajouter ou les modifier sans toucher au moteur de jeu.

### 3.6. Victoire et défaite

Chaque personnage a un objectif individuel défini au début de la partie. Exemples :

- **Le stratège :** atteindre le dixième étage avec au moins un allié en vie.
- **Le solitaire :** atteindre le dixième étage seul.
- **Le manipulateur :** faire échouer deux alliances sans être découvert.
- **Le protecteur :** faire atteindre l'étage 5 à tous les personnages.

Un personnage perd s'il est éliminé ou si la partie se termine sans qu'il ait atteint son objectif. Les objectifs sont vérifiés à la fin de chaque tour.

La partie se termine lorsque le joueur est éliminé, atteint son objectif, ou que le dixième étage est franchi. Un résumé présente les résultats et les événements importants.

### 3.7. Interface et style de jeu 2D

Le jeu s'inspire des jeux 2D classiques (RPG rétro) :

- Carte en tuiles (tilemap) pour chaque étage : salles, couloirs, portes, escaliers, objets.
- Vue de dessus, avec une caméra qui suit le joueur.
- Personnages en sprites animés (marche dans quatre directions, animations d'action et de réaction).
- Déplacement du joueur au clavier (flèches ou ZQSD) et à la souris, avec gestion des collisions.
- Dialogues dans des bulles ou une boîte de texte en bas de l'écran, avec choix de réponses.
- Menu et interface (HUD) : fiche du personnage, relations, événements, défi en cours, étage actuel.
- Effets sonores et musique d'ambiance simples.

La partie graphique utilise une bibliothèque 2D compatible avec React (par exemple Phaser ou PixiJS). Le style visuel (pixel art ou illustration), les sprites, les décors et les sons seront définis en phase de conception.

---

## 4. Exigences non fonctionnelles

### 4.1. Performance

- Action simple du joueur : moins de 1 seconde.
- Décision d'un agent IA : moins de 5 secondes en moyenne, 15 secondes au maximum avant l'action par défaut.
- Support d'au moins 10 parties simultanées.
- Affichage fluide : au moins 60 images par seconde sur un ordinateur standard.

### 4.2. Fiabilité

- Cohérence de l'état de la partie et absence de perte des sauvegardes.
- Vérification de la validité de chaque action avant exécution.
- Gestion des erreurs de communication et des pannes de l'API d'IA.

### 4.3. Maintenabilité

- Code organisé en modules indépendants : moteur de jeu, agents IA, API, interface.
- Ajout facile de nouveaux défis, cartes et règles.
- Documentation des principales fonctionnalités.

### 4.4. Sécurité

- Validation de toutes les données reçues par le backend.
- Protection des clés d'API et des opérations sensibles.
- Aucune information interne (mémoires et objectifs secrets des agents) n'est envoyée au frontend.
- Limitation du nombre de requêtes pour maîtriser les coûts de l'API d'IA.

---

## 5. Architecture technique

Architecture client-serveur en trois parties, avec séparation du frontend et du backend.

- **Backend (Python / FastAPI) :** gestion des parties et des personnages, moteur de règles, exécution des agents IA, interactions sociales, défis et progression, accès à la base de données, API pour le frontend.
- **Frontend (React) :** affichage du jeu 2D, dialogues, événements, actions du joueur, communication avec le backend.

**Communication :**

- **API REST** pour créer, charger et sauvegarder une partie et consulter l'historique.
- **WebSockets** pour le déroulement de la partie : déplacements et actions des agents, messages, événements, changements d'étage.

**Base de données (PostgreSQL) :** parties, personnages, objectifs, relations, étages, défis, actions, événements, historique, états et mémoires des agents.

**Déploiement :** application conteneurisée (Docker), configuration par variables d'environnement.

---

## 6. Contraintes techniques

- Backend en Python avec FastAPI, interface en React, base PostgreSQL.
- Échanges de données en JSON.
- Code organisé et documenté.
- Fonctionnalités testées avant l'intégration finale.
- Appels au LLM limités et optimisés pour réduire coût et latence.

---

## 7. Livrables

- Dossier de conception (architecture, diagrammes UML, base de données).
- Base de données (schéma PostgreSQL et scripts).
- Backend (code source FastAPI).
- Frontend (code source React et jeu 2D).
- Agents IA (trois agents autonomes).
- Moteur de jeu (règles, défis, progression).
- Assets graphiques et sonores du jeu.
- Tests unitaires et d'intégration.
- Documentation technique (installation, configuration, exécution).
- Application finale fonctionnelle.

---

## 8. Phases de réalisation

1. **Analyse :** besoins, règles du jeu, spécifications.
2. **Conception :** architecture, UML, base de données, style visuel.
3. **Backend :** API et moteur de jeu.
4. **Intelligence artificielle :** agents, mémoire, validation des réponses.
5. **Frontend :** jeu 2D, cartes, sprites, interface.
6. **Intégration :** connexion frontend, backend et base de données.
7. **Tests :** vérification, corrections, validation.
8. **Livraison :** documentation et application finale.

---

## 9. Critères d'acceptation

- [ ] Le joueur peut démarrer et terminer une partie sans erreur bloquante.
- [ ] Chaque partie initialise quatre personnages aux personnalités et objectifs distincts.
- [ ] Le joueur peut déplacer son personnage sur la carte et effectuer toutes les actions prévues.
- [ ] Les agents produisent une action valide dans plus de 95 % des cas, les autres étant remplacées par une action de repli.
- [ ] Les délais de la section 4.1 sont respectés.
- [ ] Une alliance, une négociation et une trahison sont réalisables et enregistrées.
- [ ] Une partie complète de dix étages est jouable de bout en bout.
- [ ] Les objectifs individuels sont vérifiés à chaque tour.
- [ ] Une partie sauvegardée puis rechargée retrouve le même état.
- [ ] Le frontend et le backend communiquent sans perte de message.
- [ ] Les tests passent avec une couverture d'au moins 70 % du moteur de jeu.
