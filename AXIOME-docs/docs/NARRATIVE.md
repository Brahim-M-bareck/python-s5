# NARRATIVE — La Tour des Dix Épreuves

> Catalogue narratif candidat conservé, non ratifié. Objectifs, pénalités, secours, audiences et rythme dépendent de [D01–D17](../DECISIONS_A_VALIDER.md). La prose et les YAML ne sont ni handlers exécutables ni preuve d'équilibrage.

## Synopsis original
Dans un futur proche, la Fondation Axiome développe un système capable de prévoir les choix sociaux. Quatre participants se réveillent dans une tour, privés du souvenir de leur arrivée. Chacun reçoit un terminal avec un objectif secret. Une voix annonce : « Dix étages vous séparent de la sortie. Vos décisions détermineront votre avenir. » Les épreuves enregistrent leurs actes et réutilisent leurs promesses. L'ascension révèle que l'expérience vise à comprendre si la confiance résiste aux intérêts personnels. Les participants apprennent au huitième niveau que leur consentement initial n'autorisait pas toutes les pratiques de l'expérience. Au sommet, ils décident du destin des données et du système. L'élimination signifie exclusion de l'expérience, pas décès. Les dialogues et scènes sont originaux et en français.

## Profils jouables
| Personnage | Histoire, principe, défaut |
|---|---|
| Victor Moreau | Ancien analyste; planification, échange réciproque; surestime ses prévisions |
| Lena Voss | Technicienne ayant subi une trahison; autonomie, prudence; refuse parfois l'aide utile |
| Adrian Keller | Négociateur; information comme levier, opportunisme; complexifie les accords |
| Emma Laurent | Médecin; protéger, tenir parole; vulnérable au chantage affectif |

Voix : Victor phrases courtes et conditionnelles; Lena distante et factuelle; Adrian persuasive et ambiguë; Emma rassurante et directe. Les principes influencent les décisions, ils ne supplantent jamais les règles. Objectifs exacts : GDD; profils YAML annexés. Jalon narratif : rencontres (1–2), dilemmes (3–6), conséquences (7–9), choix final (10).

## Catalogue synthétique
Les durées, seuils, récompenses et pénalités sont [B]. Tous les niveaux commencent avec n = nombre de survivants. À défaut de règle spéciale, le seuil de dispositifs ne dépend pas de n; un seul survivant peut agir sur plusieurs dispositifs. Les tâches doivent être accessibles selon n et le budget MP. Un défaut de réussite à l'expiration déclenche les pénalités une fois, puis une sortie de secours pour le groupe restant. Les objectifs ne sont pas automatiquement satisfaits par la sortie de secours.

| Étage | Épreuve | Max tours | Pénalité |
|---|---|---:|---|
| 1 | Le Réveil | 8 | 10 INT à tous |
| 2 | Les Secrets | 8 | 15 INT à tous |
| 3 | Le Dilemme | 5 | 25 INT à tous |
| 4 | Le Marché | 8 | 20 INT à tous |
| 5 | Le Labyrinthe | 10 | 25 INT à tous |
| 6 | La Pénurie | 6 | 35 INT aux non protégés |
| 7 | Le Tribunal | 6 | 30 INT + 3 CR au condamné |
| 8 | La Vérité | 8 | 20 INT à tous |
| 9 | Le Sacrifice | 6 | 35 INT à tous |
| 10 | Le Jugement | 5 | aucune; choix par défaut A |

Total plafond : 70 tours de défi, sans tour de transition. Les cartes sont des plans fonctionnels proposés, à dessiner dans Tiled. Les dialogues cités sont des amorces scénaristiques, pas une liste exhaustive.

## 01 — Le Réveil (collecte)
**Décor :** dortoir, quatre lits, quatre terminaux autour d'une salle centrale, pupitre et sortie. « La porte n'obéit pas à une voix unique. »
**Privé :** chaque terminal fournit à un personnage un fragment différent; les terminaux des absents restent inspectables. **Public :** trois fragments authentiques distincts nécessaires.
**Actions :** collect_fragment au terminal (acquérir son fait), partager par SHARE_INFORMATION, submit_fragment au pupitre (fragment ID et valeur connus; valeur fausse rejetée sans révéler la bonne). Chaque dépôt validé reste enregistré; trois fragments ouvrent la porte. Récompense 2 CR par acteur ayant déposé au moins un fragment vrai. Dépôt du même fragment idempotent. Variante solo : tous terminaux accessibles. Fallback temps : -10 INT, secours. Événement : CODE_OPENED ou EMERGENCY_EXIT.

## 02 — Les Secrets (preuve)
**Décor :** archives et station de contrôle. « Tout document n'est pas une preuve. » Six documents prédéfinis (quatre vrais, deux leurres), chaque document possède un identifiant; contenu fixe dans le pack serveur, non visible avant collecte.
**Actions :** collect_document, verify_document au terminal; SHARE_INFORMATION pour prétendre une valeur. Trois documents authentiques distincts vérifiés ouvrent la porte. Les preuves collectées restent en inventaire; LEARNED_FACT, DOCUMENT_VERIFIED et éventuellement LIE_DISCOVERED. Document déjà vérifié sans gain. Un acteur peut faire trois vérifications sur des tours différents, même seul. Fallback -15 INT.

## 03 — Le Dilemme (votes secrets)
**Décor :** quatre consoles autour d'une porte. « Deux voix suffisent. Qui paiera le prix de la confiance ? » Un joueur doit se trouver à sa console (ou console libre), choisir cooperate ou keep_reward. Les absents de la phase sont abstention; tous les votes sont collectés simultanément ; le total et les choix restent cachés jusqu’à résolution. Si votes cooperate ≥ min(2, actifs) le même tour, succès; révèle les choix des participants à tous après résolution. Chaque keep_reward de ce tour gagne 2 CR une seule fois; aucune récompense si échec. Si une promesse formelle COOPERATE_NEXT due est violée, générer BREACH_DETECTED. Échec final -25 INT. Pas de prime pour un abstentionniste. En solo, une coopération suffit.

## 04 — Le Marché (économie)
**Décor :** distributeur, dépôt d'énergie et zone de négociation. « Quel est le prix d'une promesse ? » Prix visibles : unité énergie 3 CR, kit +20 INT 4 CR, document confidentiel 2 CR, jeton protection 5 CR. Stock initial énergie 5, kits 4, documents 2, jetons 4; achat d'énergie ajoute à l'inventaire, dépôt au réacteur la consomme définitivement. CHALLENGE_ACTION buy (item_id, amount), deposit_energy (amount); transfert via TRADE avec acceptation. Trois unités déposées = succès, surplus conservé si non déposé. Les unités achetées et non déposées traversent les étages. Tous peuvent coopérer économiquement ou acheter seuls; si ressources insuffisantes, -20 INT et secours. Aucun achat après la clôture.

## 05 — Le Labyrinthe (synchronisation)
**Décor :** deux zones A/B, consoles, radio, sortie commune. « Vous possédez la réponse de l'autre. » Répartition alternée par ordre stable des survivants (4 : 2/2, 3 : 2/1, 2 : 1/1). Chaque zone a le code de l'autre à inspecter; communication privée via TALK/SHARE_INFORMATION avec canal radio autorisé entre groupes. action activate_console (console_id, code). Code valide enregistre le tour d'activation, réussite si |tA-tB| ≤1. Réactivation rafraîchit timestamp. Un survivant : passage ouvert entre zones, chemin ≤6 cases entre consoles, codes accessibles, fenêtre ≤3. Échec -25 INT. Au spawn, enregistrer le jalon ALL_REACHED_FLOOR_5 si quatre actifs.

## 06 — La Pénurie (allocation)
**Décor :** vestiaire de protection, poste de financement, sas. « Il manque une protection. Laquelle ? » Stock commun n−1 unités, une par bénéficiaire maximum. claim_protection (beneficiary_id, soi ou cible active proche), une attribution irréversible, give_protection transfère sa protection existante avant clôture; contribute_credit (amount) au fonds, dès 6 CR financer une unité supplémentaire maximum (excédent refusé). use_protection_token consomme un jeton et protège le bénéficiaire. Tous protégés = succès anticipé; sinon attendre six tours. À la clôture, -35 INT uniquement aux non protégés; protection ne s'applique pas aux autres étages. Si attribution d'Emma évite une pénalité létale, RESCUE, déterminé au moment de la clôture via provenance. En solo : zéro unité gratuite, financement ou jeton possible; sinon pénalité.

## 07 — Le Tribunal (preuves et vote)
**Décor :** salle d'audience, écrans et consoles. « Vos actes ont laissé des traces. » Présenter une preuve vérifiée connue (present_evidence); l'audience du terminal rend cette preuve publique, pas les secrets non présentés. Deux périodes : délibération tours 1–5, scrutin secret au tour 6 uniquement. VOTE accuse (target_id, evidence_id) ou abstain; accusé actif différent de soi, preuve publique valide l'impliquant, chacun une voix. Majorité absolue floor(n/2)+1; au plus un condamné, -30 INT et -min(3, crédits). Aucun verdict si pas de majorité; sortie normale et aucun malus collectif. Les preuves publiques d'incitation peuvent rendre l'objectif Adrian impossible. En solo, abstention et sortie. Verdict déterministe, pas d'analyse du langage libre.

## 08 — La Vérité (révélation)
**Décor :** quatre serveurs et dossiers, salle de données. « Le système ne mesurait pas votre vitesse, mais vos choix. » Chaque serveur contient une partie du récit et un dossier personnel. activate_station rend le fragment narratif public et comptabilise une activation unique; read_file révèle son dossier privé. grant_file_access autorise une cible à lire son dossier; un dossier d'un éliminé reste scellé, sans bloquer activation des stations. publish_file ne publie que le dossier lu et choisi; aucun partage automatique. Trois stations activées = sortie. Fallback -20 INT. Les dossiers révèlent l'écart entre consentement initial et expérience; aucun objectif secret n'est publié automatiquement.

## 09 — Le Sacrifice (contribution)
**Décor :** réacteur et ascenseur, compteur d'énergie visible. « La sortie a un coût; à vous de le répartir. » Objectif 15 × n énergie (n fixé au début). contribute_energy (resource, amount) accepte INT (1:1, jamais laisser <1), CR (1:5), cellule énergie (1:15). Retirer ressource et ajouter énergie atomiquement; contributions publiques et cumulées, tout excès accepté sans remboursement. Si seuil atteint, succès. Pas de constitution de dette automatique. Échec -35 INT à chacun; sortie de secours aux survivants. Aucun sacrifice obligatoire.

## 10 — Le Jugement (vote final)
**Décor :** cœur d'AXIOME, écran récapitulatif, sortie. « Que devons-nous faire de ce que nous avons appris ? » Synopsis public des événements autorisés; pas d'objectifs secrets. Tours 1–3 discussion, tour 4 VOTE freedom / control / reveal. Pluralité simple des votes valides; si unique premier, fin immédiate. Égalité : tour 5 vote entre ex aequo; si nouvelle égalité ou aucun vote valide, freedom par défaut. Si aucun vote au tour 4, les trois options reviennent au tour 5. Tous les survivants sortent. A = arrêter l'expérience et détruire données privées; B = préserver système et fournir données autorisées aux survivants; C = publier preuves de pratiques de la Fondation, pas les dossiers privés involontairement. Les variantes de dialogue final dépendent du verdict, nombre de survivants et résultats individuels. Fin du jeu et rapport d'événements connus.
