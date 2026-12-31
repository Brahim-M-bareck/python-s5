# Informations à compléter et questions pour l'équipe

Ce document accompagne les chapitres 0 à 3 et le plan du chapitre 4. Il s'agit d'un document de travail, et non d'un chapitre rédigé du rapport. Les constats techniques sont rattachés au commit `f73fcd0`, sur la branche explorée `integration/floors-3-4`.

Le cahier des charges de référence validé pour le rapport est `docs/Cahier-des-charges-jeu-2d.md`. Les futures réponses de l'équipe devront être distinguées de l'état du code à ce commit.

## 1. Informations institutionnelles

| Information | Réponse |
|---|---|
| Établissement et département | [À COMPLÉTER] |
| Formation et niveau | [À COMPLÉTER] |
| Année universitaire et groupe | [À COMPLÉTER] |
| Encadrant ou enseignant | [À COMPLÉTER] |
| Noms des membres | [À COMPLÉTER] |
| Date de remise et date de soutenance | [À COMPLÉTER] |
| Consignes complémentaires du cours | [À COMPLÉTER] |

L'intitulé du cours communiqué est « Préparation Certificat Python ». La création d'une page de garde ou d'une mise en page n'est pas incluse dans ces fichiers.

## 2. Organisation et contributions

Qui a réalisé, relu et intégré chaque partie du projet ? Préciser les contributions effectives, les travaux partagés et les éventuels changements de responsabilité : [À COMPLÉTER]. Les dossiers attribués à des propriétaires dans les documents de planification ne démontrent pas à eux seuls les contributions réelles.

Quelles ont été les dates de début de travail, les périodes de disponibilité et les principales difficultés rencontrées ? Réponse : [À COMPLÉTER]. Les dates de commits ne seront pas utilisées pour calculer des durées de travail. L'historique décrit des versions enregistrées, pas les séances de conception, de programmation ou de discussion.

Quel outil ou document a servi au suivi réel du projet ? Quel calendrier a été effectivement suivi ? Réponse : [À COMPLÉTER]. Le tableau `docs/phases/README.md` n'est pas aligné sur toutes les implémentations présentes au commit de référence.

## 3. Périmètre et règles à confirmer

### 3.1. Version présentée à l'évaluation

Le rapport doit-il décrire uniquement l'état au commit `f73fcd0`, ou une version ultérieure sera-t-elle retenue avant la remise ? Réponse : [À COMPLÉTER]. Toute actualisation nécessitera une nouvelle comparaison du code et des résultats ; elle ne devra pas modifier rétroactivement les résultats attribués à `f73fcd0`.

Les dix étages restent la cible des documents normatifs. Quel périmètre sera effectivement présenté lors de l'évaluation du cours ? Réponse : [À COMPLÉTER]. Au commit étudié, les étages 1–4 sont reliés et les moteurs 5–10 sont absents.

### 3.2. Variantes de règles

| Sujet | Implémentation actuelle | Prévu dans les documents de référence | Question |
|---|---|---|---|
| Étages 1–2 | Coffres, leviers, dossiers, dépôt et signature de documents | Catalogue de collecte de fragments et de vérification de documents | Quel statut définitif pour les variantes ? [À COMPLÉTER] |
| Étage 3 | Énigme de symboles et pénalité d'intégrité à expiration | Dilemme de coopération et élimination, avec définitions encore en attente | Une révision normative a-t-elle été approuvée ailleurs ? [À COMPLÉTER] |
| Étage 4 | Marché et ressources supplémentaires, conditions locales de sortie | Dépôt d'énergie selon le catalogue approuvé | Quels ajouts sont retenus pour la livraison ? [À COMPLÉTER] |
| Objectifs individuels | Pas d'évaluation générale des quatre objectifs de campagne | Vérification à chaque tour et conditions de fin | Qui doit préciser et valider les définitions en attente ? [À COMPLÉTER] |
| Continuité des souvenirs | Transfert 1→2, mais plusieurs mémoires réinitialisées en 2→3 | Mémoire pertinente conservée sur la campagne | Quel contrat de transfert final ? [À COMPLÉTER] |
| Langue | Étages 1–2 multilingues ; étages 3–4 arabes uniquement | Dialogues français | Quand et comment le français sera-t-il disponible partout ? [À COMPLÉTER] |

Le document `docs/floors-3-4/LOCAL-RULES.md` décrit les écarts locaux. Il ne remplace pas une ratification des décisions encore marquées en attente. Aucune règle nouvelle ne doit être inventée pour combler ces différences dans le rapport.

## 4. Architecture et technologies

Quelle application sera utilisée pour la démonstration : `axiome.main:app`, une version intégrée ultérieure ou l'application distincte `features/challenges_floors/api.py` ? Réponse : [À COMPLÉTER]. Leurs fonctionnalités de stockage, d'accès et de communication ne sont pas interchangeables.

Quels arguments l'équipe a-t-elle effectivement discutés pour FastAPI, PostgreSQL, React et Phaser ? Existe-t-il un compte rendu ou une référence ? Réponse : [À COMPLÉTER]. Les chapitres actuels expliquent l'adéquation technique observable sans attribuer à l'équipe des choix non documentés.

PostgreSQL a-t-il été utilisé dans l'environnement de démonstration, et avec quel schéma appliqué ? Réponse : [À COMPLÉTER]. Le dépôt PostgreSQL présent ne suffit pas à démontrer son activation. SQLAlchemy et Alembic sont des dépendances déclarées, sans usage applicatif identifié dans le périmètre exploré.

## 5. Agents et intégration du LLM

Quel fournisseur et quel modèle sont officiellement retenus ? Quelles limites de requêtes, de coût et de délai sont acceptées ? Réponse : [À COMPLÉTER]. Ne fournir dans le rapport ni clé API, ni jeton, ni mot de passe, ni chaîne de connexion contenant un secret.

Des essais LLM réels ont-ils été réalisés avec des résultats conservés et vérifiables ? Pour chaque essai, préciser le commit, le modèle, le nombre de tentatives, les réponses valides avant repli, les délais et les erreurs : [À COMPLÉTER]. Les rapports historiques ou exemples de configuration ne remplacent pas un protocole identifié.

**Implémentation actuelle.** La campagne reliée impose des politiques déterministes et désactive le LLM. **Prévu.** L'intégration des agents LLM doit préserver les règles, la confidentialité et la reprise. La stratégie de conservation des décisions externes pour permettre cette reprise reste à préciser : [À COMPLÉTER].

## 6. Résultats de vérification et éléments de preuve

### 6.1. Résultats établis pendant l'exploration

Les résultats suivants correspondent au commit `f73fcd0` :

| Vérification | Résultat observé | Limite |
|---|---|---|
| Suite backend | 1 053 tests réussis, 679 sous-tests réussis, 1 test ignoré | Le test PostgreSQL n'a pas été exécuté |
| Suite frontend Vitest | 56 tests réussis dans 9 fichiers | Ne constitue pas un parcours navigateur complet |
| Avertissement backend | Avertissement de dépréciation lié au client de test FastAPI/Starlette utilisant HTTPX | N'a pas empêché la réussite de la suite |

La vérification backend a été effectuée avec les appels LLM réels désactivés et sans configuration de test PostgreSQL. La suite a été lancée sans cache pytest et avec un emplacement temporaire dédié pour les fichiers de tests. Le frontend a été vérifié par Vitest avec son cache désactivé.

Le relevé complet de la machine, des versions effectivement installées et de l'horodatage de cette vérification reste [À COMPLÉTER]. Les versions déclarées dans les manifestes sont disponibles, mais ne doivent pas être présentées comme un inventaire matériel et logiciel mesuré.

### 6.2. Résultats encore nécessaires

| Élément attendu | État actuel de la preuve | Information à fournir |
|---|---|---|
| Couverture d'au moins 70 % du moteur | Non mesurée pendant l'exploration | Rapport, périmètre couvert, commande et commit [À COMPLÉTER] |
| Reprise avec PostgreSQL réel | Test dédié présent mais ignoré | Base de test, schéma, procédure et résultat [À COMPLÉTER] |
| Lint et construction | Outils présents, résultats non établis par cette exploration | Sorties de Ruff, ESLint et TypeScript/construction [À COMPLÉTER] |
| Parcours navigateur | Scripts présents, non relancés pendant l'exploration | Scénario, navigateurs, commit et résultats [À COMPLÉTER] |
| Dix parties simultanées | Pas de qualification établie ici | Protocole de charge et mesures [À COMPLÉTER] |
| Délais des actions et des agents | Pas de mesure établie ici | Matériel, réseau, échantillon, moyenne et maximum [À COMPLÉTER] |
| Fluidité de l'affichage | Pas de mesure établie ici | Machine, scène, durée et mesure des images par seconde [À COMPLÉTER] |
| Validité brute des réponses LLM | Pas de qualification établie ici | Nombre de tentatives et résultats avant repli [À COMPLÉTER] |
| Déconnexion et resynchronisation WebSocket | Intégration partielle | Test de reprise et vérification des événements [À COMPLÉTER] |
| Parcours complet des dix étages | Impossible avec les moteurs actuels | Implémentation puis validation de bout en bout [À COMPLÉTER] |

Une durée totale de suite de tests ne doit pas être convertie en latence moyenne des actions. Le nombre de tests ne permet pas non plus de déduire un taux de couverture ou une conformité globale.

## 7. Déploiement et conservation des données

Quel environnement doit accueillir l'application finale ? Quels composants seront conteneurisés et qui assurera leur exploitation ? Réponse : [À COMPLÉTER]. Le Compose actuel ne déclare que PostgreSQL.

Quelle politique de sauvegarde est prévue : fréquence, conservation, copie externe et procédure de restauration ? Quels objectifs de perte de données et de délai de reprise sont acceptés ? Réponse : [À COMPLÉTER]. Ces propriétés ne peuvent pas être déduites du remplacement d'un fichier JSON ou de la présence d'un volume persistant.

Comment la perte des informations de session sera-t-elle expliquée au joueur ? Réponse : [À COMPLÉTER]. L'interface principale utilise `sessionStorage` ; elle ne fournit pas de compte permettant de récupérer une partie depuis n'importe quel navigateur.

## 8. Sources et ressources

Les sources internes utilisées sont le cahier des charges, les décisions approuvées, les documents d'architecture et d'API de `AXIOME-docs/`, le schéma SQL, les règles locales 3–4, les manifestes, le code, les tests et l'historique Git. Elles sont citées par leur chemin dans les chapitres.

Quelles documentations externes l'équipe a-t-elle réellement consultées ? Fournir leurs titres, liens et, si nécessaire, dates de consultation : [À COMPLÉTER]. Aucune bibliographie de consultation fictive n'est ajoutée.

La provenance et les autorisations de toutes les ressources graphiques ont-elles été recensées ? Réponse : [À COMPLÉTER]. Un fichier de crédits audio existe ; les droits de l'ensemble des ressources ne sont pas réputés vérifiés pour autant.

## 9. Parties du rapport à rédiger ultérieurement

Le chapitre 4 doit être développé à partir de son plan et de courts extraits vérifiables. Le contenu définitif des chapitres 5 et 6, ainsi que la répartition des résultats, difficultés et perspectives entre ces chapitres, reste [À COMPLÉTER]. La conclusion devra distinguer les acquis Python, les fonctionnalités réellement livrées et le travail restant à la version finale retenue.

Les réponses apportées à ce document permettront de remplacer les mentions `[À COMPLÉTER]`. Une réponse de l'équipe ne devra toutefois pas être présentée comme une fonctionnalité existante sans vérification du code correspondant.
