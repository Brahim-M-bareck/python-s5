# GDD — Règles de jeu

> **Catalogue de règles candidates, non ratifiées.** Les valeurs initiales sont conservées pour comparaison, pas approuvées. Voir [D01–D17](../DECISIONS_A_VALIDER.md) : objectifs/fin/échec D01–D03 ; social D04–D07 ; confidentialité D08–D09 ; mouvement/ressources D10–D11 ; progression D12 ; perception D17. L'obligation de sortir pour gagner ne remplace pas la fin anticipée du CDC. Les contrats 1.1 suivent [CONVENTIONS](CONVENTIONS.md).

## Vision et périmètre
[CDC] RPG 2D vue du dessus, quatre personnages dont un humain et trois agents LLM autonomes, dix étages, interactions en français, sauvegarde anonyme. Le moteur et non le modèle de langage arbitre les règles. Le jeu met en tension objectifs individuels et réussite collective; plusieurs personnages peuvent gagner. [D] Le joueur choisit son rôle parmi les quatre profils; tous les survivants montent ensemble, jamais de retour. Une défaite peut être individuelle sans bloquer les autres.

## État et ressources
[B] Integrity (INT) initiale 100, bornée à 0–100; crédits (CR) initiaux 5, entiers positifs ou nuls; inventaire de quantités entières non négatives; 6 points de mouvement (MP), 1 action stratégique (AP) par tour. INT=0 entraîne élimination irréversible en fin de résolution. Les crédits, documents, relations, connaissances et objets transférables persistent; dispositifs et drapeaux locaux sont réinitialisés. Aucun revenu ou régénération implicite. Un kit répare 20 INT sans dépasser 100; un jeton de protection est consommé à l'étage 6. Les objets de défi sont distincts des ressources personnelles.

[D] États d'une partie : PLANNING, RESOLVING, FINISHED. Personnage : ACTIVE ou ELIMINATED; résultat séparé WON/LOST/PENDING. Étage : ACTIVE, SUCCESS ou FAILED, puis transition atomique. Les objectifs sont évalués à chaque tour, mais les quatre objectifs proposés exigent la sortie : un jalon atteint tôt ne termine donc pas la partie. Si le joueur est éliminé, la partie s'arrête immédiatement après la résolution et tous les résultats sont évalués; sinon fin au franchissement du 10e étage. Les agents éliminés n'agissent plus. Aucun joueur n'est déclaré gagnant avant la sortie.

## Tour, mouvement, arbitrage
[D] Un tour est un plan combinant destination et une action au maximum, envoi sur bouton « Confirmer le tour ». Flèches/ZQSD ou clic : prévisualisation locale de chemin A* cardinal, maximum 6 cases franchissables; annulation possible avant confirmation. Le backend recalcule le chemin de façon déterministe (ordre N,E,S,O en cas d'égalité). Nul déplacement sur mur/porte fermée, hors carte ou destination initiale d'autrui; le passage à travers une case occupée est autorisé. Les personnages n'ont pas de collisions dynamiques pendant l'animation. Aucune requête LLM par pas. L'action WAIT n'utilise pas d'AP.

1. Verrouillage logique du tour et snapshot de début; chaque agent reçoit uniquement sa projection et ses options. Le plan humain est caché.
2. Trois décisions exécutées en parallèle (ou moins si élimination); validation structurelle puis préconditions connues; substitution de repli si invalide.
3. Mouvement : résoudre destinations concurrentes par priorité tournante. Le perdant reste à son origine. Un chemin invalide rend le mouvement nul. Chaque origine est réservée : pas de permutation ou chaîne cyclique.
4. Vérifier la portée des interactions après mouvement; action impossible = échec enregistré, pas de nouveau LLM ni remboursement du tour.
5. Appliquer interactions sociales, transferts/objets, contributions de défi; au sein de chaque phase, ordre de priorité tournant sauf votes et choix simultanés (collectés puis évalués ensemble).
6. Évaluer réussite avant expiration, puis récompenses OU pénalités une seule fois; appliquer protection si applicable, élimination, relations et objectifs. Transition de tous les survivants aux spawns du niveau suivant; fin si joueur éliminé ou dernier niveau résolu.
7. Persister atomiquement puis diffuser uniquement les événements autorisés.

Priorité : liste stable des quatre IDs (victor, lena, adrian, emma), rotation par (turn_number-1) modulo 4, éliminés ignorés. Pour un objet unique, le premier plan valide le reçoit, le second échoue; aucun crédit débité lors d'un échec. Les sélections de vote sont invisibles durant la résolution et les résultats le sont selon le défi. Un personnage ne peut pas réagir à une action du même tour. Les effets de la résolution sont déterministes pour mêmes entrées + version de contenu.

## Catalogue d'actions
| Type | Paramètres et règle |
|---|---|
| WAIT | Aucun; transition normale |
| TALK | target_id, message FR, 1–500 caractères |
| SHARE_INFORMATION | target_id, fact_id, asserted_value; jamais révélation automatique des secrets |
| INSPECT | object_id; distance ≤1; résultat observable par acteur |
| PROPOSE_ALLIANCE | target_id, engagement autorisé, durée 1–10 tours, message optionnel |
| TRADE | target_id, give/receive (CR ou items); offre, pas de transfert immédiat |
| ACCEPT_PROPOSAL / REJECT_PROPOSAL | proposal_id; destinataire seul; offre du tour précédent minimum |
| BREAK_ALLIANCE | alliance_id; membre actif |
| USE_ITEM | item_id, target_id; consommer sur succès |
| CHALLENGE_ACTION | option_id et paramètres autorisés du niveau |
| VOTE | option_id, target_id ou evidence_id si exigé par défi |

Toutes sauf WAIT coûtent 1 AP; déplacement fait partie du plan. Les interactions privées et commerciales exigent distance Manhattan ≤2 et visibilité directe (raycast sur grille sans mur ni porte fermée); dispositifs à ≤1. Un canal radio autorisé au niveau 5 déroge à la portée. Les options non offertes sont interdites; certaines dépendent de l'arrivée prévue, vérifiées à nouveau après arbitrage.

## Social : propositions, alliances et mensonges
Offre candidate créée au tour t, répondue dès t+1, expiration fin t+3. Aucun transfert avant acceptation ; stocks, activité et portée vérifiés atomiquement. Une seule alliance active par paire est proposée. **Modèle documentaire révisé sous D04–D06 :** proposition PROPOSED/ACCEPTED/REJECTED/EXPIRED/FAILED ; alliance ACTIVE/CLOSED ; engagement PENDING/FULFILLED/VIOLATED/CANCELLED. Un engagement précise obligés, bénéficiaires, sujet et échéance globale. Son accomplissement ne ferme pas implicitement l'entité alliance ; la règle de fermeture reste à ratifier. Le moteur n'interprète pas le texte libre comme obligation. Aucun transfert ni alliance forcé par le LLM.

Les messages libres peuvent contenir bluff, promesse informelle ou rumeur; seul un claim structuré comparé à une preuve vérifiée donne une détection machine. L'action SHARE_INFORMATION lie une déclaration à son émetteur, identifiant de fait et valeur affirmée; le moteur conserve la vérité séparément. Vérification ultérieure par un document ou terminal autorisé permet d'émettre LIE_DISCOVERED. L'attribution d'une rupture à Adrian nécessite un lien causal explicite : offre ou incitation structurée acceptée avec référence à un engagement actif, puis violation par le destinataire pendant la période. Un événement INDUCED_BREACH contient les IDs distincts et la preuve éventuelle; le texte seul ne suffit pas.

[B] Relations directionnelles par paire (12): confiance 50, affinité 50, suspicion 0, hostilité 0; clamp 0–100. Aide +10 confiance, promesse tenue +15, ressource utile +10 affinité, refus -5 affinité, mensonge découvert -20 confiance/+20 suspicion, trahison -35 confiance/+25 hostilité, sauvetage +25 confiance. Dédupliquer par (event, observer, target, rule). Seuls observateurs autorisés sont affectés. Une alliance officielle est séparée des métriques; le joueur ne lit pas la matrice des agents.

## Connaissance et présentation
[D] Réalité serveur ≠ connaissance individuelle. Règles publiques, état du défi public; vision six cases Manhattan et ligne de vue; messages privés uniquement parties concernées. Connaissance : FACT, OBSERVATION, CLAIM, BELIEF, SECRET; provenance, date, confiance (0–1), vérification, visibilité. Les agents reçoivent leurs mémoires et leurs relations sortantes, jamais les secrets d'autrui ni la vérité omnisciente. Le joueur voit les positions observables, ses stocks/objectif, alliances connues et impressions (pas les métriques internes des agents).

UI : menu nouvelle partie/reprendre, choix de personnage, carte Phaser, HUD INT/CR/MP/AP/étage/tour, panneau défi et actions, inventaire, historique filtré, dialogue privé avec champ libre et choix structurés, écran de fin (résultats personnels autorisés et événements connus). « Agents en réflexion » avec retour immédiat sur confirmation; boutons désactivés en RESOLVING. Animations de marche et de réaction, sons d'ambiance originaux/licenciés; possibilité muet. Cible PC clavier/souris; responsive UI secondaire. La caméra suit le joueur, la carte non visible est masquée côté serveur pour les objets secrets.

## Objectifs vérifiables
| Rôle | Prédicat à la sortie |
|---|---|
| Victor | Actif et sorti, un allié actif sorti, alliance active depuis ≥3 tours révolus |
| Lena | Active et sortie, aucune alliance active, contribution individuelle réussie sur ≥3 étages distincts (événement SOLO_CONTRIBUTION) |
| Adrian | Actif et sorti, ≥2 destinataires distincts d'INDUCED_BREACH, aucune attribution prouvée à un observateur autre que lui |
| Emma | Active et sortie, les quatre personnages ont atteint le niveau 5 actifs, ≥1 RESCUE documenté |

SOLO_CONTRIBUTION : action validée apportant directement une contribution acceptée au défi, sans autre acteur comme condition de cette action; ne requiert pas solo intégral du niveau. RESCUE : transfert ou protection attribué à Emma évite une pénalité qui aurait fait tomber la cible à zéro, selon le moteur (contre-factuel local; pas une intuition du LLM). Si aucun sauvetage possible, objectif non accompli; équilibre à tester et variante à discuter. Les objectifs privés ne sont révélés aux autres personnages que par règle explicite; écran final : résultat de chacun, pas de dump des secrets/chaînes de raisonnement.

## Décisions à ratifier
[D] Les sorties de secours remplacent l'élimination systématique du CDC exemple étage 3 : les pénalités INT rendent l'élimination possible sans soft lock. [B] Toutes les durées, coûts et seuils sont des paramètres initiaux. Le temps d'un tour humain n'est pas limité par défaut. Une partie peut durer jusqu'à 70 tours de défi (plus aucun tour de transition). Les tests doivent confirmer l'intérêt des dix étages, l'identité des agents et la viabilité de chaque objectif.

### Précision des engagements
Sémantiques candidates D05–D07 : COOPERATE_NEXT vise cooperate au due_turn global sur le floor subject_id ; SHARE_ITEM vise un transfert validé de l'objet subject_id ; SUPPORT_VOTE vise l'option subject_id ; NON_BETRAYAL vise absence de rupture ou présentation de preuve jusqu'à échéance. Le contrat documentaire TRADE utilise désormais `incitement` (commitment_id, requested_behavior, due_turn), qui remplace le marqueur ambigu `induce_breach_of`. L'acceptation de l'incitation, la violation et les preuves doivent être reliées ; leur causalité et audiences ne sont pas ratifiées. Les effets automatiques correspondants restent bloqués par D07.
