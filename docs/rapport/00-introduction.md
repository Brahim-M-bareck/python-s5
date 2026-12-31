# Introduction

## Contexte du projet

AXIOME est un projet de jeu 2D de simulation sociale et stratégique, présenté dans le cadre du cours « Préparation Certificat Python ». Le scénario prévu place quatre personnages dans un bâtiment de dix étages. Le joueur contrôle l'un d'entre eux, tandis que les trois autres prennent des décisions automatiquement. À chaque étage, un défi met en relation la progression collective et les intérêts individuels. L'entraide peut faciliter le passage, mais les personnages peuvent aussi retenir une information, refuser une proposition ou rompre une promesse.

Ce sujet permet d'appliquer Python à un système plus large qu'un exercice isolé. Le programme doit représenter des données, faire respecter des règles, traiter des requêtes, gérer des erreurs et conserver une partie. Le backend est donc le centre de ce rapport. L'interface graphique est nécessaire pour rendre le jeu accessible, mais elle sert principalement à afficher les informations autorisées et à transmettre les choix du joueur.

Les informations institutionnelles et la composition de l'équipe restent à préciser : établissement, formation, année universitaire, encadrant et membres du groupe [À COMPLÉTER].

## Problématique

La difficulté principale consiste à faire coexister des comportements sociaux variés et des règles vérifiables. Un personnage peut annoncer qu'il coopérera sans nécessairement respecter son engagement. Le logiciel doit distinguer ce qui a été dit, ce qui a réellement été fait et ce que chaque participant est autorisé à connaître. Il doit également éviter qu'un rechargement de page ou une requête répétée produise un état incohérent.

La problématique retenue est donc la suivante : comment concevoir, en Python, un backend capable de contrôler une simulation sociale au tour par tour, de protéger les informations privées et de permettre la reprise d'une partie ? Cette question concerne autant la modélisation du domaine que la séparation des responsabilités entre moteur, agents, API et stockage.

## Objectifs et périmètre étudié

Le [cahier des charges](../Cahier-des-charges-jeu-2d.md) prévoit une campagne de dix étages, trois agents reposant sur un modèle de langage externe, une persistance PostgreSQL et des communications REST et WebSocket. Un principe structure cette cible : les agents proposent des décisions, mais le moteur reste responsable de leur validité et de leurs conséquences.

L'implémentation actuelle, examinée au commit `f73fcd0`, relie les étages 1 à 4. Elle comprend des moteurs Python, une API FastAPI, une interface React/Phaser et une sauvegarde en mémoire ou dans des fichiers JSON. Dans cette campagne, les agents sont des politiques déterministes : leurs décisions sont calculées par le programme à partir de l'état disponible. L'intégration du LLM est partielle et appartient à une application distincte consacrée aux étages 3 et 4. PostgreSQL et les WebSockets y sont également présents, sans être intégrés au parcours principal.

Le rapport distingue ainsi les exigences prévues, les mécanismes réellement implémentés et les éléments restant à compléter. Les tests exécutés pendant l'exploration correspondent au commit `f73fcd0` ; ils ne constituent pas une validation de toutes les exigences du produit final.

## Organisation du rapport

Le premier chapitre analyse les besoins et les règles du jeu. Le deuxième présente la conception du backend, les principaux modèles, la persistance et les échanges réseau. Le troisième explique les technologies utilisées en insistant sur Python et FastAPI. Le chapitre consacré à la réalisation du backend est fourni ici sous forme de plan détaillé ; son développement, les chapitres suivants et la conclusion seront rédigés ultérieurement.

Les observations reposent sur le code, les tests, les fichiers de configuration et les documents du dépôt. Les dates de commits servent uniquement de repères dans l'historique des versions. Elles ne permettent pas de déterminer la durée du travail ni la répartition des tâches entre les membres.
