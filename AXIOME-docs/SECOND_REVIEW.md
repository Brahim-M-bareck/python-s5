# AXIOME — Seconde revue indépendante du pré-plan

Date : 19 décembre 2026. Référence examinée : commit `33ae5f7923fc7c2d3e325ce5ca255a388a5a73e4`, arbre initialement propre.

## 1. Verdict général

**NON PRÊT POUR LE MVP.**

La révision fournit une architecture documentaire nettement structurée : autorité du snapshot, séparation des projections, journal durable, transaction de résolution, idempotence, deadline persistante, fencing et registre des tentatives LLM. Les exemples passent leurs schémas ; le DDL passe ses assertions sur PostgreSQL isolé lors de cette revue.

Cela ne suffit pas à autoriser l'implémentation de la tranche jouable :

- Aucune des 17 décisions n'est approuvée ; plusieurs déterminent directement les résultats attendus du MVP.
- Le scénario « étage 3 → zone d'arrivée » n'a pas de contrat de création ni d'état de sortie complet.
- Les options paramétrées ne décrivent pas complètement les commandes sociales ; les options après déplacement des agents restent ambiguës.
- Les audiences, la publication des dialogues et certaines données nécessaires aux projections/restaurations restent à préciser.
- Les douze parcours sont des intentions de tests, pas des preuves exécutées, et ne suffisent pas encore à mesurer l'intérêt social ou l'autonomie.

**L'absence de code n'est pas, à elle seule, un motif de refus de démarrage.** Les blocages de démarrage sont les décisions et contrats manquants, pas l'absence des résultats M01–M12 qu'il faudra produire pendant l'implémentation. Des investigations techniques limitées peuvent être cadrées séparément ; elles ne valent ni ratification du gameplay ni acceptation du MVP.

Références : `docs/MVP.md`, « Périmètre », « Fin de démonstration proposée », « Acceptation » ; `DECISIONS_A_VALIDER.md`, statut et D01–D17 ; `docs/ROADMAP.md`, J0–J3.

### Convention de lecture

Sauf mention du CDC, les chemins cités sont relatifs à `AXIOME-docs/`. Pour les JSON, les noms de propriétés et les pointeurs `$defs/...` désignent les sections examinées. **VALIDÉ** signifie ici suffisamment spécifié sur le plan documentaire, jamais « fonctionnement du jeu testé ». Un composant peut avoir une structure validée et une efficacité technique non démontrée.

## 2. Vérifications réellement effectuées

### 2.1 Lecture et rapprochements

- Lecture du CDC original `../docs/Cahier-des-charges-jeu-2d.md`, notamment §§2, 3.3–3.7, 4.1–4.4 et 9, sans modification.
- Lecture des 13 documents de `docs/`, de `README.md`, `contracts/README.md`, du registre des décisions, de `CHANGELOG_PREPLAN.md` et de `VALIDATION.txt`. Ces deux derniers sont des déclarations historiques, pas les preuves de cette revue.
- Examen des 17 schémas JSON et 12 exemples, des dix configurations d'étages, des quatre profils et de leurs références croisées.
- Lecture du DDL, des assertions SQL et des deux validateurs ; distinction entre vérification structurelle et invariant applicatif.
- Lecture des cinq sources DOT et de `diagrams/sequence.puml` ; présence des rendus SVG/PNG contrôlée par le validateur. Pas d'audit visuel exhaustif ni de nouvelle compilation des rendus revendiqués.
- Parcours raisonné des quatre acteurs, de la création à la reprise après panne, exposé en §4. Il s'agit d'une analyse de contrats, pas d'une simulation exécutée.

Les profils YAML concordent avec `docs/NARRATIVE.md`, « Profils jouables », pour les identités, motivations et voix ; leurs `objective_handler` concordent avec `docs/GDD.md`, « Objectifs vérifiables », et le snapshot d'exemple. Les dix YAML concordent avec le catalogue narratif pour les durées, principaux seuils, ressources, pénalités et transitions candidates. Le plafond de 70 tours est correct. **Cette concordance ne ratifie ni les objectifs ni l'équilibrage.**

### 2.2 Contrôles réexécutés

Environnement constaté : Linux, Python 3.13.7, PyYAML 6.0.2, jsonschema 4.19.2, referencing 0.36.2, PostgreSQL 17.10.

| Commande depuis la racine du dépôt | Résultat réellement obtenu | Portée |
|---|---|---|
| `python3 -B AXIOME-docs/validate_docs.py` | Succès : 17 schémas, 187 références locales, 12 exemples, 3 fixtures de branches, 10 configurations, 4 profils, 17 décisions PENDING, 41 liens Markdown, 14 cas négatifs rejetés, 2 exemples d'annexes concordants | Validation documentaire ; dix cartes référencées explicitement signalées absentes |
| `python3 -B AXIOME-docs/validate_sql.py` | Succès : neuf tables, deux index explicites, huit assertions négatives ; rollback des fixtures, arrêt et suppression du cluster temporaire | Exécution réelle du DDL sur socket privée dans `/tmp/opencode` ; aucune base existante ni partie réelle restaurée |

Les 41 liens correspondent à l'exécution avant ajout de ce rapport. Le script documentaire vérifie surtout titres/durées du récit, vocabulaire des handlers, seuils dupliqués et exemples ; il ne compare pas automatiquement toute la sémantique du GDD au récit. Ses cas de confidentialité rejettent des **clés supplémentaires**, pas des secrets placés dans un champ autorisé (`validate_docs.py`, lignes 245–274 et 321–326).

### 2.3 Sondes documentaires complémentaires en mémoire

Un script ponctuel Python, sans fichier ajouté et sans logique du jeu, a utilisé `Draft202012Validator`, `FormatChecker` et un registre local des schémas pour vérifier les mutations suivantes des exemples :

| Mutation | Résultat observé | Interprétation |
|---|---|---|
| Observation de Lena contenant une relation `source_id=victor`, `target_id=emma` | Acceptée par `agent-observation` | Le schéma ne garantit pas les relations sortantes du destinataire |
| Valeur de connaissance remplacée par un marqueur fictif de secret tiers | Acceptée par `agent-observation` | La provenance et l'autorisation doivent être garanties par le projecteur |
| `known_facts` du joueur contenant un `SECRET` avec un marqueur tiers fictif | Acceptée par `player-state` | Un fait secret propre peut être légitime ; seul le contrôle d'audience peut distinguer la fuite |
| Paramètre d'option `commitment: {type: object, required: true}` | Refusé par `options` | Le langage de paramètres ne représente pas un terme social imbriqué |
| Snapshot `floor_03` avec handler `market_deposit` et état de marché structurellement valide | Accepté par `snapshot` | La concordance étage/handler/contenu épinglé exige un invariant supplémentaire |
| `state.updated` externe version 4/séquence 13 contenant l'exemple PlayerState version 3/cursor 12 | Accepté par `public-event` | L'égalité enveloppe/projection/cursor exige un invariant supplémentaire |

Ces sondes **ne démontrent aucune fuite ni corruption dans un service**, puisqu'il n'existe pas. Elles démontrent les limites exactes des garanties apportées par les schémas. Références : `contracts/agent-observation.schema.json`, `relationships` et `knowledge` ; `contracts/definitions.schema.json`, `$defs/parameter` et `$defs/public_fact` ; `contracts/snapshot.schema.json`, `floor_state` ; `contracts/public-event.schema.json`, branche `state.updated`.

### 2.4 Ce qui n'a pas été testé

Aucun moteur, handler, agent réel, appel fournisseur, serveur HTTP/WS, worker concurrent, rendu Phaser, carte Tiled, performance, équilibrage, sauvegarde de partie ou restauration applicative. Aucun parcours M01–M12 exécuté. Aucun taux de validité IA, temps de récupération ou FPS obtenu. Les dix cartes absentes ne permettent pas une vérification de traversabilité.

## 3. Incohérences, lacunes et limites découvertes

### C01 — Les règles candidates ne sont toujours pas une référence métier exécutable — P0

`docs/GDD.md`, « État et ressources » et « Objectifs vérifiables », exige la sortie pour tout objectif candidat et termine sur élimination humaine ou dernier étage. Le CDC §3.6 prévoit également la fin quand le joueur atteint son objectif. Le préambule du GDD reconnaît ce conflit et D02 le soumet à arbitrage : **ce n'est donc pas une contradiction cachée, mais un blocage reconnu et non résolu**.

D03 laisse aussi ouverte la conséquence du dilemme ; D04–D06 la durée et la violation des engagements ; D10–D12 le mouvement, les budgets et la progression. Programmer les résultats attendus maintenant imposerait un choix métier. Le registre `decisions.json` contient effectivement 17 `PENDING` et aucune approbation.

### C02 — Création et sortie du scénario MVP non représentées de bout en bout — P0

`contracts/create-game.schema.json` accepte seulement `character_id`. `docs/API.md`, table des routes, ne définit aucun sélecteur de scénario ni configuration serveur équivalente. `contracts/snapshot.example.json` commence à l'étage 3, ce que `docs/ANNEXES.md`, « Vérifications reproductibles », qualifie correctement de fixture, pas de création légale de campagne.

À l'autre extrémité, `docs/MVP.md`, « Fin de démonstration proposée », recommande une zone d'arrivée sans `game.finished` ni WON. Or `content/floors/floor_03.yaml`, `transition`, mène à l'étage suivant ; `floor_04.yaml` décrit un marché complet. Les phases réseau sont seulement PLANNING/RESOLVING/FINISHED, et `/summary` exige FINISHED. Aucun contrat ne définit le comportement de la zone d'arrivée, l'arrêt des intentions, le bilan ni son reload.

Il faut préciser, après D13, comment sélectionner et versionner le scénario, initialiser ses quatre rôles et connaissances, terminer la démo, conserver sa progression et empêcher un tour vers un contenu non livré. Aucune forme particulière de solution n'est imposée ici.

### C03 — Les options ne couvrent pas le contrat social et le déplacement des agents — P0

`contracts/turn-plan.schema.json`, branches PROPOSE_ALLIANCE et TRADE, attend des objets `commitment`, `give`, `receive`, voire `incitement`. Les termes comprennent des listes d'obligés et bénéficiaires. Pourtant `contracts/definitions.schema.json`, `$defs/parameter`, ne propose que des types scalaires, sans objets, listes ni règle de reconstruction d'un objet depuis des paramètres aplatis.

Une UI pourrait coder les formulaires depuis TurnPlan, mais elle devrait encore inventer comment connaître les engagements, ressources, quantités et combinaisons **autorisés** pour l'option courante. Aucun exemple d'OptionsResponse social n'est livré. Le partage d'un type JSON ne résout pas ce manque de sémantique.

`docs/API.md`, « Projections et carte », construit les options pour une destination proposée. L'humain dispose de GET `/options?x=&y=`. En revanche `agent-observation.schema.json` transporte une liste d'options sans destination associée, alors que l'agent doit choisir déplacement et action en un appel et n'a pas d'outils (`docs/AI-SPEC.md`, « Agent et passerelle »). Le dossier ne précise pas si cette liste porte sur l'origine, toutes les destinations atteignables ou des options conditionnelles. Il manque une définition exploitable des combinaisons mouvement/action offertes aux agents.

### C04 — Perception et audiences : séparation de principe, politique incomplète — P0

Les frontières sont correctement posées dans `docs/SECURITY.md`, « Projections », et `docs/GDD.md`, « Connaissance et présentation ». Les objets publics n'exposent pas directement `world_facts` ni la matrice complète. Mais D17 recommande encore une matrice d'audiences qui n'est pas fournie.

À définir par événement : destinataires, moment de calcul, contenu autorisé, visibilité de l'échec d'action, proposition/alliance connue d'un tiers, rupture, découverte de mensonge et élimination distante. Pour le mouvement, manque une règle de visibilité lorsque observateur et cible se déplacent simultanément : positions avant/après, étapes synchronisées ou autre convention. Le raycast doit aussi trancher les coins de grille. Ces choix déterminent les segments publiables.

`events.audience` dans `database/schema.sql` valide un ensemble de rôles, pas l'autorisation métier ; `agent-observation` n'impose pas l'identité des relations. Les sondes du §2.3 confirment cette limite. Il faut des projecteurs à listes de champs autorisés et des invariants de destinataire, puis des tests de non-divulgation. **Aucune non-divulgation effective n'est aujourd'hui démontrée.**

### C05 — Publication des dialogues volontairement bloquée ; les contrats sociaux doivent la suivre — P0

`docs/SECURITY.md`, « Dialogue : D08/D09 bloquantes », interdit explicitement de publier directement le message du décideur. C'est une bonne frontière. Mais `TurnPlan.TALK` ne représente que le texte libre, sa cible et son canal, sans contrat d'intention publiable correspondant à l'option déterministe de D09.

La frontière doit couvrir aussi les `message` optionnels de PROPOSE_ALLIANCE/TRADE, `SHARE_INFORMATION.asserted_value`, les labels d'action et les textes dérivés des connaissances. Un schéma fermé n'empêche pas qu'un secret soit recopié dans un champ de texte autorisé. Après D08/D09, il faut spécifier conversion ou rejet, conséquences sur l'AP, repli de publication et journalisation, avec un exemple de sortie autorisée. Aucun filtre sémantique efficace n'a été testé.

### C06 — Snapshot utile, mais restauration complète et projection non entièrement spécifiées — P0 pour le MVP

`contracts/snapshot.schema.json` contient bien les quatre personnages, douze relations, ressources, propositions, alliances, engagements, connaissances par rôle, vérité moteur, état de handler et objets dynamiques. La phase hors snapshot est intentionnelle et cohérente avec `docs/CONVENTIONS.md`, « Sources d'autorité » : **son absence n'est pas un bug**.

En revanche, restaurer une partie exige au moins `games` et sa coordination, session, jobs/ACK, tentatives/coûts, décisions, journaux/audiences et artefacts épinglés. Les mémoires récentes et épisodiques sont reconstruites depuis le journal ; un fichier snapshot seul ne les contient pas. Le résumé est dérivé, pas un substitut aux événements. Cette dépendance est cohérente avec `docs/DATABASE.md`, mais doit être explicitée dans un scénario de restauration vérifiable.

État insuffisamment localisé ou règle de reconstruction manquante :

- Découvertes de carte et dernier état connu d'objets hors vue : `map_view` ne distingue que cellules actuellement visibles/collisions connues ; aucune structure dédiée de découverte par rôle dans le snapshot. Une représentation par `knowledge` est possible, mais non définie.
- Alliances et engagements connus d'un tiers : les collections canoniques n'ont pas d'audience. Une reconstruction par événements peut convenir ; son algorithme et sa dépendance à la conservation du journal ne sont pas spécifiés.
- Fin : la projection de résumé exige `ending`, absent du snapshot et de `games` comme champ dédié. Le reconstruire depuis `game.finished` est possible, mais le traitement d'une purge/rétention doit être défini.
- Versions de projection/mémoire : `llm_attempts.projection_version` existe, mais le lien entre `memory_summaries.format_version`, `memory.summary_version` et la migration de projection n'est pas défini.

Il ne s'agit pas d'affirmer que ces données sont impossibles à stocker : **le contrat actuel ne dit pas suffisamment où se trouve leur autorité et comment les restituer sans invention**. Il manque un exemple non vide après interaction sociale, puis après transition, et la liste des dépendances de restauration. L'exemple initial vide ne démontre pas cette capacité.

### C07 — Réconciliation UI et historique : plusieurs mappings absents — P1, à fermer pour les interactions MVP

`contracts/public-event.schema.json`, branche `message.received`, ne contient que `sender_id` et `message` : pas de destinataire ni canal. Il faut définir le traitement d'un message émis par le joueur et sa reconstruction dans le bon dialogue après reload. Les choix du dilemme doivent être révélés après résolution (`docs/NARRATIVE.md`, §03), mais aucun payload typé ne porte ces choix ; un `action.resolved.label` pourrait les raconter sans offrir un contrat exploitable pour les vues et tests.

`PlayerState.known_facts` transforme `asserted_value` typé en `claim` textuel et omet `disclosure`. Le passage à SHARE_INFORMATION, qui exige `fact_id` et `asserted_value`, n'est pas défini : quelles valeurs le joueur peut-il sélectionner, inventer ou partager ? Ces permissions pourraient venir des options, mais aucun exemple ne le montre.

`AgentObservation` fournit `public_rules`, mais pas d'équivalent explicite du `challenge.public_progress` joueur ; le mapping des compteurs publics de défi vers observation, mémoire ou objets doit être documenté, notamment pour les futurs étages. Une information publique au joueur ne doit pas être involontairement indisponible aux agents.

### C08 — Arbitrage : socle déterministe, cas limites sans résultat unique — P1, certains bloquent les fixtures MVP

Le chemin cardinal N/E/S/O, la priorité tournante, les origines réservées, la portée après mouvement et le succès avant expiration sont décrits (`docs/GDD.md`, « Tour, mouvement, arbitrage »). Restent à trancher ou expliciter :

- Mouvement invalide : GDD prévoit un mouvement nul ; `docs/TEST-PLAN.md`, U02, annonce un refus ; API annonce 422 pour plan invalide. Distinguer invalidité connue avant acceptation, plan IA remplacé et conflit découvert à la résolution ; préciser si l'action associée subsiste.
- Console : `docs/NARRATIVE.md`, §03, demande d'être « à sa console (ou console libre) » ; GDD autorise les dispositifs à distance ≤1. Définir console assignée/libre, distance exacte et concurrence sur une console, avec 1–4 survivants.
- Les phases sociales précèdent transferts/objets et défi, mais le classement précis des ACCEPT_PROPOSAL de type TRADE et des ruptures/échéances n'est pas une table d'ordonnancement. Le résultat d'une acceptation et d'une rupture concurrentes doit être défini sous D05/D06.
- Les termes « aide », « ressource utile », « refus » des variations relationnelles n'ont pas encore tous un déclencheur structuré ni une direction d'effet explicite (GDD, « Social »). Il faut une table événement → observateur → cible → effet, en plus de la déduplication.

### C09 — Idempotence et reprise : conception solide, garanties encore applicatives — P1

Points documentaires suffisants : recherche de clé avant conflit de version, ACK immuable, job unique y compris ERROR, deadline fixée à l'acceptation, fence et lease vérifiés au commit, transaction unique, diffusion après commit et déduplication par séquence. Références : `docs/RUNTIME.md`, « Acceptation idempotente », « Deadline, lease et fencing », « Commit unique » ; `database/schema.sql`, `turn_jobs`, `turn_decisions`, `public_events`.

**Aucun double effet certain n'a été trouvé dans ce protocole décrit. Aucun test de double effet n'a été exécuté.** Les contraintes SQL ne réalisent pas elles-mêmes le compare-and-set du fence, la vérification de version ou le commit multi-tables.

Précisions nécessaires :

- Canonicalisation : RUNTIME réclame une « représentation numérique définie » sans la définir. Fournir des vecteurs attendus pour ordre des clés, Unicode, nombres, propriétés optionnelles et valeurs par défaut.
- Reprise des résultats : la réutilisation d'un résultat validé d'un ancien claim doit être distinguée d'une réponse tardive non exécutable. Fixer les conditions et dates faisant foi, les versions comparées et le statut de validation du `provisional_plan`.
- ERROR : préciser l'autorité d'intervention, la trace durable et le traitement de `claim_count/max_claims` lors d'une reprise autorisée après épuisement ; ne pas créer un nouveau job pour contourner l'idempotence.
- Reconnexion : les principes de watermark/cursor sont présents ; spécifier aussi la fin du replay, le traitement d'un lot tronqué et l'absence de signal transitoire. Les égalités de `state.updated` doivent être des invariants testés, pas supposées garanties par JSON Schema.

### C10 — Restauration et appels externes : le rollback de sauvegarde ouvre un cas supplémentaire — P1

`docs/DATABASE.md`, « Sauvegarde et restauration », décrit correctement DB + artefacts, environnement isolé, absence d'envoi LLM au démarrage et rapprochement UNKNOWN. Cependant, une restauration antérieure à un appel réellement envoyé peut aussi **perdre la ligne de tentative elle-même**. La contrainte UNIQUE(job,rôle) ne protège pas un historique qui n'existe plus dans la sauvegarde restaurée.

Le runbook doit définir le traitement de la fenêtre perdue et l'autorisation de reprendre les envois, pas seulement réconcilier les lignes UNKNOWN présentes. Cela affecte les coûts et l'engagement « aucun second envoi automatique », sans invalider le protocole de crash processus à DB intacte. À tester après choix du fournisseur et de D15 ; aucun incident réel n'est prétendu ici.

### C11 — Mémoire persistante : modèle présent, critères de reconstruction incomplets — P1

Les couches, budgets, obligations hors résumé et tri importance/récence/source_seq sont définis dans `docs/AI-SPEC.md`, « Mémoire et connaissance » et « Maintien de mémoire ». Mais les scores d'importance, la sélection par interlocuteur/situation et le mapping des événements internes vers faits, promesses et impressions restent à formaliser. `database/schema.sql`, `events.payload`, est libre ; aucun catalogue d'événements internes typés n'est livré.

Un résumé présent après reload ne prouve ni la provenance, ni le maintien des croyances contradictoires, ni l'utilisation de la mémoire dans la décision suivante. Définir une trace attendue avant/après trahison et recharge, y compris événement invisible aux tiers et dépassement de contexte. Les journaux originaux nécessaires ne doivent pas être purgés sans règle compatible avec D15.

### C12 — Catalogue de campagne : correspondance des valeurs, contenu encore incomplet — P1 hors MVP / P2 de suivi

Les YAML ne sont pas des handlers exécutables et les cartes manquent, ce que TDD reconnaît. Les pièces suivantes sont notamment encore à définir avant leurs étages : acquisition/structure des preuves d'incitation (D07 ; NARRATIVE §07), contenu et identité des documents confidentiels du marché (NARRATIVE §04), dossiers personnels lus au niveau 8 (YAML §settings ne fournit que les fragments narratifs).

TRADE impose deux ressources de quantité ≥1 et n'identifie pas un document individuel (`definitions`, `$defs/resource_amount`). GDD mentionne transferts et SHARE_ITEM ; il faut préciser si un don gratuit et le transfert d'une preuve/document identifié sont requis, et comment ils se représentent. Ne pas inventer ces mécaniques à partir d'un objet générique `confidential_document`.

Ces lacunes ne justifient pas d'exiger les neuf étages complets avant le MVP. Elles doivent être suivies et leur exclusion du MVP explicite, surtout si un parcours social utilise déjà échange ou partage d'objet.

### C13 — Les critères de performance ne doivent pas remplacer silencieusement le CDC — P1

`docs/TEST-PLAN.md`, « Critères mesurables », associe « action simple <1 s » au RTT ACK/lecture ; ce n'est pas le délai de l'action appliquée. `docs/TDD.md`, « Performance et disponibilité », et D14 reconnaissent correctement la différence. Le plan de tests doit rester conditionné à l'arbitrage, et distinguer ACK, attente, décision, commit et rendu.

M11 demande dix parties synchronisées ; TEST-PLAN propose dix tours, alors que l'étage 3 dure au plus cinq tours. Préciser si la charge utilise plusieurs parties successives ou un scénario technique distinct, sans modifier silencieusement le gameplay. Les 200 tentatives proposées ne sont ni un résultat obtenu ni automatiquement une preuve statistique que le taux réel dépasse 95 %.

### C14 — Chaîne de ratification à synchroniser — P2

`character-profile.schema.json` et `floor-config.schema.json` imposent `decision_status=PENDING` ; `validate_docs.py`, lignes 217–224, exige toutes les décisions PENDING. C'est cohérent pour cette livraison candidate, mais ces contrôles devront évoluer lors d'une ratification, conformément à la procédure du registre. Sinon une approbation légitime ferait échouer la validation documentaire.

Le diagramme de classes indique 1–4 actifs, alors qu'une résolution peut éliminer les quatre avant FINISHED (GDD, pénalités et élimination). Ajuster ultérieurement la cardinalité ou préciser le domaine d'application du diagramme. Ce point n'invalide pas le schéma, qui conserve les quatre rôles.

## 4. Parcours complet du joueur et des trois IA

Parcours examiné : humain Victor, IA Lena/Adrian/Emma, scénario étage 3, tentative de négociation, vote, transition, reload et crash. Les choix concrets des agents ne sont pas supposés produits par un LLM. Une branche sociale contrôlée est nécessaire pour analyser l'engagement sans prétendre qu'il survient naturellement.

| Étape | Ce que les documents permettent de décrire | Ce qui impose encore d'inventer une règle ou un contrat |
|---|---|---|
| 1. Début | Choisir Victor, créer session et partie, trois autres rôles indépendants, ressources candidates et version 0 | Sélection du scénario étage 3, allocation des slots/spawns, connaissances initiales et état de démo : C02. Sources : API, routes ; TDD, « Cartes » ; snapshot d'exemple |
| 2. Chargement carte | PlayerState/map_view, asset public, dimensions, objets filtrés, caméra Phaser | Carte réelle absente ; collision inconnue, découvertes persistantes et contrat d'export Tiled à compléter : C04/C06. Sources : API, « Projections et carte » ; TDD, « Déterminisme, configurations et cartes » |
| 3. Déplacements | Victor prévisualise ; les trois IA proposent une destination ; chemin serveur, rotation et résolution déterministes candidats | Ratification D10 ; traitement exact du mouvement invalide, visibilité des trajectoires et placement aux consoles : C04/C08. Sources : GDD, « Tour » ; TEST-PLAN U02–U04 |
| 4. Interactions possibles | GET options pour destination humaine, revalidation après mouvement | Options sociales imbriquées et options conditionnelles de déplacement des IA non définies : C03 ; état public de défi des IA à expliciter : C07 |
| 5. Décisions IA | Snapshot de début commun, trois projections distinctes, appels parallèles, plan humain caché, repli individuel | Le transport est défini ; contenu exact des options, informations accessibles et politique publiable manquants. Priorités de repli à départager quand plusieurs choix sont également possibles. Sources : AI-SPEC, « Pipeline et repli » ; C03–C05 |
| 6. Social | Victor peut proposer à Lena ; réponse au plus tôt au tour suivant ; alliance et engagement sont distincts | D04–D06/D09, fermeture, obligation après changement d'étage, messages publiables et effets relationnels : C05/C08. Si deux IA coopèrent dès le premier tour, cette branche peut finir avant l'acceptation ; ce n'est pas un résultat de test |
| 7. Résolution | Après mouvement, portée, phases, votes simultanés, succès avant timeout, effets une fois, élimination puis transition | D03 et limites console ; ordre social/échéances ; fin MVP D13. Sources : GDD, NARRATIVE §03, floor_03 ; C01/C02/C08 |
| 8. Mémoires | Lena reçoit ses événements autorisés ; Adrian et Emma seulement les leurs ; obligations structurées conservées | Matrice d'audiences, événements internes typés, sélection/reconstruction des souvenirs : C04/C11. Aucun partage implicite de la promesse privée n'est autorisé |
| 9. Publication | Commit préalable, journal public contigu, `state.updated` final, React/Phaser consomment la même projection | Destination/canal des dialogues, détail révélé des votes et filtrage temporel des animations : C04/C05/C07. « Public » signifie ici visible par le joueur de cette partie, pas visible par tous les rôles |
| 10. Sauvegarde | Autosave atomique du tour ; snapshot et journaux ; artefacts versionnés | Ensemble exact de restauration et données de connaissance/projection : C06 ; politique D15. Aucun bouton save n'est requis par le contrat actuel |
| 11. Reconnexion | Jeton + game_id, GET cohérent avec cursor, replay/dédup, coordination_version, pas de réapplication métier | Contrat de fin de replay/lot tronqué et données UI manquantes : C07/C09 ; reprise de zone de démo : C02. La convergence réelle reste à tester |
| 12. Crash | Nouveau claim/fence, deadline inchangée, décisions retenues, commit unique, pas de nouvelle tentative automatique existante | Frontière résultat validé/tardif, reprise ERROR et restauration antérieure aux envois : C09/C10. SLO D14 ; aucun test de worker exécuté |

**Conclusion du parcours :** le protocole technique principal est descriptible ; la boucle complète n'a pas encore un résultat et des données uniques à chaque étape. Les exemples JSON isolés ne constituent pas une trace cohérente de cette boucle : ils sont expressément fictifs (`docs/ANNEXES.md`, « Vérifications reproductibles »).

## 5. Analyse des 17 décisions

Chaque référence Dxx ci-dessous désigne la section exacte `## Dxx` de `DECISIONS_A_VALIDER.md`. Toutes restent à approuver par le commanditaire ; les observations ci-dessous ne sélectionnent aucune option. Les conséquences du registre sont généralement transversales, rarement détaillées **pour chaque option**.

| Décision | Formulation et distinction des options | Conséquences à compléter et dépendances | Obligatoire avant démarrage du MVP ? |
|---|---|---|---|
| **D01 — Objectifs** | Problème exact ; A/B distincts, C demande une nouvelle conception plutôt qu'une option comparable. Les exemples CDC ne sont pas déjà des prédicats complets | A : préciser « seul », « allié », « découvert », accès aux jalons et fins précoces. B : viabilité des contributions, alliance ancienne et sauvetage nécessaire ; C : coût de redéfinition. Dépend D02, D04–D07, D12 | **Oui pour les objectifs/motivations et progrès utilisés dans le MVP**, ou report partiel explicitement accepté. Les handlers complets de campagne peuvent attendre |
| **D02 — Fin anticipée** | Conflit CDC bien posé ; A respecte le CDC, B nécessite amendement. Pas des options équivalentes en conformité | Définir priorité objectif/élimination/transition, résultat des autres rôles et état évalué. A raccourcit certaines parties ; B change durée et sens des objectifs. Dépend D01/D13 | **Oui**, y compris distinction fin de partie/fin de démo |
| **D03 — Échec du dilemme** | Problème correctement posé ; A incomplet sur points/égalités/coopération isolée ; B précis sur malus/seuil ; C ouvert | A peut éliminer un rôle déterminant ; B conserve davantage de survivants sans garantir intérêt social ; C doit fournir seuil et cas 1–4 actifs. Dépend D01/D11/D12 | **Oui**, c'est le handler du MVP |
| **D04 — Alliance/engagement** | Problème historique bien identifié ; le terme « Actuel » renvoie au pré-plan avant révision selon le préambule. A change objectif et cycle ; B sépare les entités | Pour A comme B : fermeture, expiration, élimination, renouvellement, engagements survivants. Le contrat révisé sépare déjà les structures sans approuver leur durée de vie. Dépend D01/D05/D06 | **Oui**, M05 ne peut avoir d'oracle sinon |
| **D05 — Obligation/durée** | Plusieurs problèmes regroupés. A unilatéral/B réciproque distincts ; C peut inclure A et B, donc pas une alternative exclusive | Décider séparément signataires, obligés, quantité/sujet, acceptation, début/fin de durée, date déjà dépassée et changement d'étage. A et B changent qui peut trahir ; C complexifie options/UI. Dépend D03/D04/D06/D12 | **Oui**, pour les termes MVP |
| **D06 — Trahison** | Distinction licite/violé/observé pertinente. A/B distincts ; C peut les combiner par type | A sanctionne même une rupture sans dette ; B nécessite échéance et obligation ; C exige table complète. Ajouter annulation, élimination, expiration et audiences. Dépend D04/D05/D07/D11/D17 | **Oui**, trahison et mémoire sont dans M05/M07 |
| **D07 — Attribution** | Le défaut de causalité est correctement identifié. A convention/B chaîne structurée/C jugement LLM distincts ; C contredit l'autorité du moteur sans amendement | A change le sens d'une manipulation ; B exige preuves/acquisition/audiences ; C ajoute nondéterminisme et coût, pas seulement une préférence narrative. Dépend D01/D06/D08/D17 | **Pas le handler complet**, si son report est acté. **Oui pour la frontière du report** : aucune incitation validée ni victoire Adrian revendiquée par une simple rupture |
| **D08 — Secrets** | Problème exact ; A interdit, B permet certaines divulgations, C rend des objectifs partiellement publics. B/C peuvent se recouvrir sans liste de données | Définir pour chaque catégorie ce qui est divulguable, à qui et par quel canal ; B/C nécessitent amendement et mise à jour des tests. Dépend D01/D09/D17 | **Oui**, confidentialité exigée dès le MVP |
| **D09 — Dialogue** | Trois architectures réellement distinctes. A reste sous-spécifiée sur intentions de bluff et négociation ; C incompatible avec garantie forte inchangée | A nécessite catalogue + contrat ; B nécessite entrée nettoyée, coût/appel et qualification de l'inférence ; C change la garantie. Étendre aux messages d'offres et claims. Dépend D08/D11/D14/D16 | **Oui**, sans quoi TALK n'a pas de sortie publiable implémentable |
| **D10 — Mouvement** | A tactique/B trajectoires dynamiques distincts ; C est encore une demande de conception | A : traversée des personnages et ressenti ; B : résolution des chemins/coût ; C : interaction temps réel/tour à spécifier. Inclure console, positions visibles et exploration. Dépend D11/D12/D17 | **Oui**, avant moteur de déplacement et intégration Phaser |
| **D11 — Ressources/rythme** | Problème pertinent, mais mélange stocks, AP/MP, parole, portée et relations. C est une démarche expérimentale, pas une configuration alternative | A peut réduire les occasions sociales ; B doit définir quota, ordre et déclenchement des paroles, donc appels/coûts ; C nécessite paramètres d'essai et critères d'arbitrage. Dépend D03/D05/D09/D10/D16 | **Oui pour un jeu de règles expérimental autorisé** ; équilibrage final après essais |
| **D12 — Progression** | A catalogue/B réussite obligatoire distincts ; C peut amender A ou B. L'approbation en bloc cache dix mécaniques | B peut bloquer une partie ou exiger reset/abandon ; A impose secours et pénalités ; C doit fournir variantes par étage. Préciser état des offres/engagements et arrivées. Dépend D01/D03/D05/D13 | **Oui pour étage 3 et transition MVP**, catalogue complet différable avec suivi |
| **D13 — Fin de démo** | Problème bien posé ; A bilan/B zone/C étage complet sont distincts si leur périmètre est borné | A démontre peu la transition ; B exige contenu et état de démo ; C élargit le coût. Définir création, arrêt, reload, bilan et objectifs sans confondre avec victoire. Dépend D01/D02/D12 | **Oui**, bloque C02 et M12 |
| **D14 — Délais** | Distinction ACK/action et panne correcte. B « garantie renforcée » ne définit pas encore une exigence mesurable | A : SLO disponible et panne séparés ; B : périmètre de disponibilité, capacité/coût et comportement hors service. Aucune garantie universelle pendant panne DB. Dépend D09/D16 et quota | **Oui pour le protocole et les métriques** ; valeurs finales de récupération à qualifier par essai |
| **D15 — Sauvegarde/anonymat** | Problème correct ; A/B distincts mais « export/récupération » recouvre plusieurs solutions. RPO/RTO/rétention sont explicitement des choix séparés | A : jeton perdu irrécupérable ; B : identité, sécurité et support supplémentaires ; les deux exigent politique de restauration des jobs/coûts. Dépend D08/D16/C06/C10 | **Oui pour le mode MVP, les données conservées et le protocole d'essai** ; objectifs d'exploitation définitifs avant production, pas nécessairement avant toute ligne de MVP |
| **D16 — Moyens/calendrier** | Incertitudes correctement identifiées ; A et B sont plutôt deux étapes successives que deux alternatives | A permet jalons sans date garantie ; B exige estimation/capacité. Manquent modèle, quotas, plafond de coût, machine, responsables et disponibilité. Dépend D09/D14/D15 | **Oui pour moyens, budget d'essai et responsables** ; pas besoin de promettre une date finale avant le MVP |
| **D17 — Perception** | Problème exact ; A ratifie un candidat, B autorise une modification encore non définie | Pour les deux : matrice par événement, visibilité temporelle, cartes découvertes, radio, votes et audiences sociales. Impacts majeurs sur mémoire, UI et preuves. Dépend D06/D08/D09/D10/D12 | **Oui**, protection des informations et animations dès le premier tour |

Le registre gagnerait à décomposer les décisions composites et à nommer les amendements au CDC. Cette revue ne modifie ni le registre ni ses recommandations. Une recommandation, même marquée A ou B, n'est pas une approbation.

## 6. Analyse des 12 parcours MVP

Source exacte : `docs/MVP.md`, « Acceptation : tous les parcours requis », M01–M12. **Statut de tous : NON DÉMONTRÉ.** Le tableau évalue la qualité de la preuve demandée, pas le résultat d'un test.

| Parcours | Ce qu'il peut réellement prouver | Insuffisance et complément nécessaire |
|---|---|---|
| **M01 Exploration** | Une vraie intégration carte/caméra/input/sprites | Ajouter démarrage depuis menu, choix des quatre rôles, obstacles et portes dynamiques, sortie/rentrée de visibilité, focus, destruction de scène et reload. Pas de preuve 2D sur formulaires ou carte statique seule |
| **M02 Tour complet** | Quatre intentions, isolation des appels, déterminisme | Ajouter déplacement + action conditionnelle, conflit de destination/objet, action devenue hors portée, 1–3 IA survivantes. Trois appels réussis ne prouvent pas des décisions autonomes influencées par profil ou mémoire |
| **M03 Réussite** | Seuil, simultanéité, récompense unique | Couvrir succès immédiat et au dernier tour, abstention, bonus de keep_reward seulement en succès et divulgation des choix au bon moment ; comparer UI et état serveur |
| **M04 Expiration/élimination** | Échec et élimination mécanique, éventuellement par fixture | Distinguer élimination humaine/IA, n=1–4, fin humaine sans tour supplémentaire ; vérifier ordre résultat/transition et résumé. Fixture faible INT ne prouve pas l'équilibrage naturel |
| **M05 Social** | Proposition, acceptation, exécution puis violation dans deux branches contrôlées | Ajouter rejet, expiration, acceptation illégale, rupture licite, éloignement, concurrence et transaction de négociation/échange si au périmètre. Mesurer aussi l'apparition naturelle d'une négociation et ses choix, pas seulement une fixture |
| **M06 Connaissances** | Différence de deux observations et absence de certaines données tierces | Faire une matrice des quatre rôles et du client, avec secrets marqueurs dans textes, offres, claims, logs/erreurs/assets et mouvements cachés. Différent ne signifie pas correctement filtré |
| **M07 Mémoire** | Conservation et récupération après plusieurs tours/reload | Fixer provenance et événements attendus, contradiction, inter-étage, budget dépassé et effet sur décision suivante. Une chaîne de résumé présente ne suffit pas |
| **M08 Reconnexion** | Replay et convergence client après coupure | Ajouter cursor futur/purgé, lot partiel, réponse GET ancienne, deux onglets et coordination obsolète ; vérifier boîtes de dialogue, portes, options et commandes réactivées au bon moment |
| **M09 Worker interrompu** | Reprise processus et absence de second effet aux points indiqués | Ajouter deux workers concurrents, ancien fence répondant tard, panne pendant transaction, UNKNOWN/RESERVED, ERROR puis intervention, ACK perdu et rejeu même clé/autre payload. Les tests I01/I07–I11 existent dans TEST-PLAN mais doivent être reliés à l'acceptation MVP |
| **M10 Fournisseur défaillant** | Repli individuel et suivi des tentatives/coûts | Ajouter contexte trop grand, aucune capacité globale, coûts inconnus rapprochés, plan légal mais non publiable, et les trois agents indisponibles ensemble ; vérifier qu'aucun repli n'utilise une information privée tierce |
| **M11 Charge et rendu** | Latences, quotas et fluidité dans un environnement décrit | Fixer machine/modèle/quota, fenêtres de mesure, taux de repli acceptable et seuils ratifiés ; séparer temps agent/tour/rendu et moyenne/saccades. Décrire un scénario de charge compatible avec les cinq tours du défi |
| **M12 Reprise/transition** | Persistance inter-étage et restauration de sauvegarde isolée | Séparer sous-cas reload canonique, transition, perte de volume et restauration complète DB + artefacts + sessions + journaux + jobs + coûts. Mesurer RPO/RTO ; tester sauvegarde en RESOLVING et fenêtre d'appel externe perdue, pas seulement une partie au repos |

### Couverture des six promesses du MVP

| Promesse | Évaluation documentaire |
|---|---|
| Partie jouable | M01–M04/M12 couvrent les briques, mais aucun parcours unique sans fixture ne relie création, choix, plusieurs tours, conséquence et bilan de démo. C02 bloque l'oracle de fin |
| Boucle sociale intéressante | **Insuffisant.** M05 prouve des transitions sociales ; il ne prouve ni intérêt ni occasions naturelles. Avec une AP et un succès possible au premier tour, la négociation peut ne jamais se développer |
| Autonomie minimale | **Insuffisant.** M02/M10 valident orchestration/repli ; il faut comparer des décisions à information, souvenir ou partenaire modifié, et distinguer choix LLM/repli/mock |
| Mémoire individuelle persistante | Bonne intention M06/M07/M12 ; oracle, provenance, reconstruction et utilisation comportementale à préciser |
| Sauvegarde/restauration fiable | Bonne séparation M08/M09/M12 si les sous-cas sont explicités ; restauration réelle et concurrence restent non démontrées |
| Expérience 2D Phaser | M01/M11 sont nécessaires et pertinents ; ajouter scènes/animations dynamiques autorisées, action/réaction, transitions et audio simple prévu par CDC §3.7, ou faire approuver le report de l'audio |

### Parcours complémentaires à intégrer explicitement

1. **Parcours utilisateur continu** : nouvelle partie → rôle → déplacement → interaction → tours IA → conséquence → bilan de démo → reprise ; sans console d'administration ni fixture cachée. Tester les quatre choix de rôle, au moins par variantes du même parcours.
2. **Playtest social non scénarisé** : recueillir propositions, acceptations/refus, négociations, violations, tours avant sortie et appréciation qualitative selon un protocole approuvé. Un seuil de plaisir n'est pas inventé ici ; le commanditaire doit fixer ce qui constitue une démo sociale satisfaisante.
3. **Autonomie et mémoire causales** : scénarios comparables avec information/engagement différents, traces autorisées montrant adaptation et fidélité minimale ; inclure un état ambigu et un repli. Évaluer les trois IA, pas seulement le fournisseur.
4. **Concurrence et contrôle d'accès** : intégrer explicitement I01/I04/I07–I11 de TEST-PLAN, y compris sessions croisées, avant de déclarer le MVP accepté.
5. **Restauration opérationnelle complète** : détailler M12 avec inventaire des données et reprise d'un job en vol ; un hash du snapshot seul ne couvre ni session, ni événements, ni facture fournisseur.

M07/M08/M12 et M08/M09 se recoupent, mais ne sont pas des doublons à supprimer : mémoire, transport, processus et désastre sont des pannes différentes. Il faut préciser leurs oracles et sous-cas plutôt que compter plusieurs fois le même reload comme preuve.

## 7. Matrice de préparation à l'implémentation

| Élément | Catégorie principale | Justification / limite |
|---|---|---|
| Monolithe modulaire, moteur pur, ports LLM/DB et responsabilités React/Phaser | **VALIDÉ** | TDD, « Choix et responsabilités » ; API, « Événements et animation ». Architecture suffisamment décrite, choix de versions techniques à qualifier |
| Références communes TurnPlan et PlayerState ; structure des DTO existants | **VALIDÉ** | `turn-request.plan` et `public-event/state.updated` référencent les mêmes schémas ; ne valide pas les options sociales manquantes |
| Profils et dix YAML comme catalogue candidat | **VALIDÉ** | Concordance documentaire, settings typés et contrôles réexécutés ; aucune approbation métier |
| Principe d'autorité snapshot/coordination/journal et résumé dérivé | **VALIDÉ** | CONVENTIONS, « Sources d'autorité » ; DATABASE, « Invariants » |
| Protocole de commit unique, ACK historique, deadline et fencing | **VALIDÉ** | RUNTIME, §§acceptation/deadline/commit ; efficacité concurrente encore NON DÉMONTRÉE |
| Séparation réservations, coûts réels et capacité fournisseur | **VALIDÉ** | RUNTIME, « Tentatives et budget LLM » ; politiques de rapprochement à préciser |
| Règles métier du dilemme, social, déplacement, objectifs et fin | **À APPROUVER** | D01–D06, D10–D13 ; C01/C08 |
| Secrets, dialogue publiable et audiences | **À APPROUVER** | D08/D09/D17, puis matrice et contrats à clarifier ; C04/C05 |
| Portée du report de manipulation et du reste de campagne | **À APPROUVER** | D07 et portions différées de D01/D12 ; C12 |
| Scénario MVP et son état de fin/reprise | **À CLARIFIER** | C02, après D13 |
| Options sociales, mapping options → commandes et options IA après déplacement | **À CLARIFIER** | C03 ; définitions/parameter et agent-observation/options |
| Messages, révélation des votes, faits partageables et progression publique IA | **À CLARIFIER** | C07 ; API et schémas d'événements/projections |
| Reconstruction découvertes, connaissances sociales, ending et mémoire | **À CLARIFIER** | C06/C11 ; snapshot + journaux + artefacts |
| Canonicalisation, résultats provisoires, intervention ERROR et fin de replay | **À CLARIFIER** | C09 ; RUNTIME et tables opérationnelles |
| Moyens, fournisseur, budget, métriques, mode de sauvegarde MVP | **À APPROUVER** | D14–D16 ; C10/C13 |
| Traversabilité, collisions effectives, animations et FPS | **NON DÉMONTRÉ** | Dix cartes absentes ; M01/M11 non exécutés |
| Isolation des projections et confidentialité des textes | **NON DÉMONTRÉ** | Aucun projecteur/pipeline testé ; les sondes ne sont que structurelles |
| Idempotence réelle, multiworkers, reprise et quotas globaux | **NON DÉMONTRÉ** | Assertions DDL insuffisantes ; M08–M10 et I01/I07–I11 à exécuter |
| Autonomie, mémoire utile, intérêt social, viabilité des objectifs | **NON DÉMONTRÉ** | M02/M05–M07 à renforcer ; aucun playtest ni fournisseur exécuté |
| Restauration de partie et RPO/RTO | **NON DÉMONTRÉ** | Exécution SQL ≠ restauration ; M12/I12 requis |

## 8. Blocages P0, P1 et P2

Définition : **P0** empêche d'autoriser le MVP sans choix implicite ou contrat central inventé ; **P1** empêche sa qualification fiable ou bloque le module concerné ; **P2** relève de la cohérence secondaire et du suivi. Un point P1 touchant le périmètre retenu doit être spécifié avant ce module, même si sa preuve sera produite ensuite.

### P0 — À lever avant autorisation de démarrage

- **P0-1 :** décisions métier MVP non ratifiées et écarts au CDC non arbitrés — C01, D01–D06/D10–D13.
- **P0-2 :** création, transition et arrêt/reprise du scénario de démo sans contrat complet — C02.
- **P0-3 :** options sociales et combinaisons mouvement/action IA incomplètes — C03.
- **P0-4 :** audiences et publication des dialogues non arrêtées — C04/C05, D08/D09/D17.
- **P0-5 :** autorité/reconstruction des données nécessaires au reload social et à la restauration non complètement définies — C06.

### P1 — À spécifier pour le MVP puis à démontrer pendant sa réalisation

- Contrats d'historique/dialogue, votes et partage d'informations ; cas limites du dilemme et du social — C07/C08.
- Invariants de reprise, canonicalisation, traitement ERROR, versions et replay ; tests de concurrence absents — C09.
- Runbook de restauration incluant fenêtre perdue d'appels externes, rapprochement coûts et critères D15 — C10.
- Mémoire reconstruite et effectivement utilisée ; catalogue minimal d'événements — C11.
- Moyens, seuils de mesure et charge cohérents avec le scénario ; métriques CDC sous arbitrage — C13, D14/D16.
- Parcours continus/social/autonomie et oracles M01–M12 incomplets ; cartes et intégration réelle non démontrées — §§4/6.
- Preuves/documents/dossiers et transferts de campagne à spécifier avant leurs jalons ; seulement si retenus au MVP, ils en deviennent prérequis — C12.

### P2 — Suivi documentaire et contenu différé

- Préparer la validation des futurs statuts approuvés et synchroniser les cardinalités de diagrammes — C14.
- Décomposer les décisions composites et développer leurs conséquences option par option — §5.
- Maintenir un suivi explicite du contenu de campagne différé, des versions d'artefacts et des responsabilités ; ne pas considérer un `map_ref` comme une carte livrée — C12, ROADMAP J4–J7.

## 9. Conditions précises pour autoriser le démarrage du MVP

Les conditions ci-dessous portent sur l'autorisation de **commencer** la tranche jouable. Elles ne demandent pas de livrer le jeu avant de commencer. Aucun des choix métier n'est pris par ce rapport.

### Porte A — Accord de périmètre et de règles

1. **Ratification traçable** : pour D02–D06, D08–D11, D13 et D17, consigner option/variante, auteur habilité, date et référence ; pour D01/D12, arrêter exactement les règles et progrès utilisés dans le MVP et le contenu différé. Toute divergence avec le CDC doit être explicitement approuvée.
2. **Report borné de D07** : acter ce qui est absent de la tranche, la motivation provisoire utilisable par Adrian et l'absence de démonstration de manipulation/victoire globale. Ne pas supprimer silencieusement le rôle ni ses objectifs.
3. **D14–D16 cadrées pour le MVP** : nommer responsables et moyens, modèle/fournisseur et quotas d'essai, plafond de dépense, machine cible, mode de sauvegarde/jeton, conservation des données de test et protocole de récupération. Distinguer métriques disponibles, récupération après panne et objectifs de production différés. Toute cible provisoire est identifiée comme telle.
4. **Table des règles de la tranche** : produire un oracle unique pour succès/expiration/élimination/fin, 1–4 survivants, console/portée, coûts, cycle social, échéances et transition. Définir aussi la marge d'équilibrage autorisée sans nouvelle décision. Synchroniser prose, YAML, contrats et exemples après ratification.

### Porte B — Contrats complets et vérifiables sur papier

5. **Scénario de création et de fin** : définir sélection/configuration, initialisation des quatre rôles, spawns, données privées, état après étage 3, bilan, commandes possibles et reload de la démo ; versionner le contenu correspondant.
6. **Options et intentions** : fournir des exemples validables pour déplacement + action, TALK/partage, proposition, acceptation/refus, rupture et échange s'il est retenu ; décrire chaque champ social imbriqué et ses permissions. Définir l'ensemble de destinations/actions offert aux IA sans appel d'outil supplémentaire implicite.
7. **Matrice de confidentialité** : pour chaque événement MVP, fixer audience, moment, champs, publication textuelle et effet sur mémoire/relations ; définir visibilité des mouvements et cartes. Fournir une projection humaine et trois observations distinctes d'un même état non vide, sans informations tierces interdites.
8. **Trace complète de restauration** : fournir un état après proposition/acceptation, une branche de violation et une transition ; identifier pour chaque donnée visible ou mémorisée son autorité, sa reconstruction, ses versions et sa rétention. Inclure session, coordination, jobs, tentatives, journaux/cursors et artefacts, pas seulement snapshot.
9. **Invariants opérationnels documentés** : fixer canonicalisation avec vecteurs attendus, admissibilité des résultats provisoires/tardifs, intervention ERROR, fin du replay et resync. Décrire le cas de restauration antérieure à un envoi fournisseur et sa reprise contrôlée.
10. **Contrat carte pilote** : définir couches/propriétés Tiled, export public, collisions/découvertes, placement des quatre spawns et consoles, et critères de traversabilité. Nommer le responsable de la carte et de la zone d'arrivée. Leur réalisation/test appartient ensuite à J1/J2 ; les neuf autres cartes ne sont pas un prérequis de démarrage.
11. **Revalidation documentaire** : relancer les contrôles après synchronisation et compléter les fixtures/invariants pour couvrir social, identité des projections, concordance étage/handler et enveloppe/cursor. Les validations déjà réussies ne couvrent pas ces futurs changements.

### Porte C — Plan de preuve et passage de relais

12. **Acceptation testable** : compléter M01–M12 conformément au §6, avec préconditions, fixtures déclarées, actions, états/événements attendus, données observées et critère de réussite ; ajouter le parcours continu, playtest social et comparaison d'autonomie. Attribuer responsable et jalon à chaque preuve.
13. **Validation explicite de J0** : établir une liste de clôture C01–C11/C13 pour les portions MVP, ou un report approuvé et borné des portions réellement hors MVP. Aucun P0 ne reste ouvert. La décision d'autoriser appartient au commanditaire et à l'équipe responsable, pas à l'auditeur.

### Preuves exigibles après démarrage, avant acceptation du MVP

Réaliser les tests de moteur et de projections, intégrer une vraie carte React/Phaser, exécuter les appels au fournisseur choisi, tester concurrence/crash/replay et restauration DB + artefacts, puis produire les mesures et comptes rendus M01–M12. L'intérêt social et la mémoire utile exigent aussi un examen de traces et un playtest ; le mock et les fixtures ne les prouvent pas seuls. Une qualification échouée entraîne correction ou nouvel arbitrage, jamais une revendication de validation documentaire comme substitut.

**Verdict final à la date de cette revue : NON PRÊT POUR LE MVP.** La base technique documentaire peut être conservée ; les portes A–C doivent être franchies avant l'autorisation d'implémenter la tranche jouable.
