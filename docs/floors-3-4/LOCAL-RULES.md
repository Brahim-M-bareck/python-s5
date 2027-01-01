# AXIOME — Étages 3 et 4 : règles locales vérifiées et unifiées (branche `etage-3-4`)

> **Superseded in part (2026-12-30).** Floor-3 rules now follow `docs/DECISIONS_APPROVED.md`
> §5.2 (task R-04): the door also opens when `min(2, active)` cooperate in the same turn,
> expiration eliminates exactly one character (P-D03-2) and the "−10 INT to every active
> character on timeout" rule is removed. Pending pledges are cancelled when the floor resolves
> (D05), and a pledge always binds the player who sends it. Code paths in this file refer to the
> pre-R-03 layout (`service.py`, `floor_03.py`); see `docs/specs/FLOOR-CONTRACT.md`.

## Mise à jour temporaire — `integration/floors-3-4`

Cette section prévaut sur les descriptions historiques ci-dessous pour la partie
connectée. Elle ne modifie ni CDC ni D03/D09 ; **P2-03 reste BLOCKED**.

- Une seule campagne serveur 1→2→3→4 : même `game_id`, jeton, version et journal
  de sauvegarde rejouable. Le navigateur envoie des intentions à `/api/v1/games/{id}/plan`.
- 1→2 conserve son transfert existant. 2→3 : crédits = points finaux (plancher 0),
  intégrité initialisée à 100, éliminations conservées ; inventaires et cellules
  initialisés vides, mémoires, notes privées, faits publics et historique local
  initialisés vides. Le journal de campagne reste sauvegardé côté serveur.
- Confiance transférée dans les deux directions : −3→10, −2→20, −1→35, 0→50,
  +1→65, +2→80, +3→90 ; affinité 50, suspicion 0, hostilité 60 uniquement
  pour −3/−2, sinon 0. Les sept impressions qualitatives gardent leur sens.
- **Option 1 approuvée :** offrir son indice à un interlocuteur HOSTILE remet
  à zéro uniquement son hostilité envers le joueur. La relation inverse et
  les autres personnages ne changent pas. Sans offre, HOSTILE refuse toujours.
  L'offre conserve les effets existants (+12 confiance, −6 suspicion, mémoire
  de réciprocité). Une nouvelle demande d'indice utilise cette réciprocité.
- Position 3 publique au départ ; indices des éliminés publics ; indice propre
  visible pour chaque personnage choisi. Les autres indices s'obtiennent par
  `offer_clue` puis `request_clue`, sans consommer de tour de puzzle.
- Vérification exhaustive : 672 configurations (4 joueurs ; 2 ou 3 survivants ;
  7 valeurs de confiance pour chaque interlocuteur vivant), résolues au premier
  tour via les actions réelles du service et les seuls indices accessibles.
  Victor n'a pas d'indice positionnel supplémentaire à livrer par demande.
- Pénalité de trois erreurs et exemption de double pénalité : joueur choisi,
  plus exclusivement Victor. Dialogues et cibles de promesse suivent ce joueur.
- Joueur éliminé à l'étage 2 : fin de partie. Agents déterministes uniquement
  (`llm_adapter=None`) dans la campagne connectée, pour permettre la reprise exacte.
- 3→4 conserve personnages, crédits, intégrité, relations et mémoires acquises.
  La fin de l'étage 4 produit le handoff existant, sans étage 5 jouable ici.
- Exception D09/CDC : étages 3–4 arabes RTL uniquement ; étages 1–2 restent
  FR/EN/AR (français par défaut), avec bouton de transition traduit.

### Écarts temporaires maintenus par rapport à D03 A

Puzzle de quatre symboles, indices via dialogue, bonus résolveur +3 CR,
`abstain`, rapport +5 entre coopérants, `keep_reward` +2 CR une fois ; trois
erreurs −10 INT sur le joueur ; expiration à cinq tours −10 INT par actif
sans double pénalité ni élimination. Étage 4 : kits de réparation, jetons de
protection, sortie d'urgence −20 INT, `DEPOSIT_PLEDGE`, clairance individuelle
et handoff. Ce document ne ratifie aucune règle normative en attente.

### Deux tests existants adaptés

1. `test_floors34.py::Floor3Tests::test_solution_not_projected` : auparavant
   aucun symbole de la solution dans la projection initiale ; désormais ★
   explicitement public, les autres symboles et la solution restent absents
   de cette projection initiale sans indices propres/éliminés.
2. `translations/test_translations.py::test_nothing_french_is_sent_alone_during_real_games` :
   auparavant toute la campagne parcourue devait passer le contrôle FR/EN/AR ;
   désormais ce contrôle s'arrête à l'entrée du 3, conformément à l'exception
   arabe temporaire. Il reste inchangé pour les étages 1 et 2.

### Essai manuel

Depuis la racine : `npm --prefix frontend run build`, puis
`AXIOME_SAVE_DIR=/tmp/opencode/axiome-saves backend/.venv/bin/uvicorn axiome.main:app --app-dir backend/src --port 8000`.
Ouvrir `http://127.0.0.1:8000`, choisir un personnage, survivre aux étages 1–2,
puis cliquer sur « Continuer vers les étages 3 et 4 ». Dans le 3, choisir un
interlocuteur, partager son indice puis demander le sien ; consulter le carnet,
proposer la séquence déduite. Jouer le marché du 4 et recharger la page, puis
redémarrer le serveur avec le même dossier de sauvegarde pour vérifier la reprise.

> **Statut : document local de branche, aligné sur l'implémentation et les tests.**
> Il couvre exclusivement les étages 3 et 4. Les étages 1, 2 et 5+ ne sont pas modifiés.
> L'interface joueur est entièrement en arabe (RTL), sans mélange français/anglais.

## Principes généraux

- Les quatre personnages (**فيكتور / Victor**, **لينا / Lena**, **أدريان / Adrian**, **إيما / Emma**)
  sont **quatre compétiteurs indépendants** qui jouent chacun pour gagner, et non une équipe partageant
  un objectif unique.
- Le moteur serveur arbitre toutes les règles (`Floor3Handler`, `Floor4Handler`, `CampaignService`).
  Le frontend n'est qu'une projection publique (impressions qualitatives uniquement, jamais de
  pourcentages de confiance ni de secrets d'autrui, D08/D11/D17).
- Les décisions IA passent par `llm_adapter.py` (Groq / OpenAI-compatible) lorsque configuré et
  disponible, avec repli déterministe profil-par-profil (`agents.py`) et télémétrie honnête
  (`ai_status`: `direct` / `hybride` / `secours` / `prêt`).

## Continuité historique (Étages 1 → 2 → 3)

- Les étages 1 et 2 sont représentés par des **fixtures statiques d'entrée** (`s01-rich.json` …
  `s10-unfavorable.json` et `floor2-output.fixture.json`) contenant : crédits, intégrité, inventaire,
  relations directionnelles, mémoires privées par agent (`fulfilled_by`, `betrayed_by`, conversations),
  événements publics et notes privées isolées par propriétaire (`private_notes`).
- Chaque agent reçoit **uniquement** sa propre mémoire et sa propre note privée. Seule la note privée
  du joueur contrôlé (`player_private_note`) apparaît dans la projection publique.

## Étage 3 — لغز الرموز الأربعة (Four-Symbol Gate Puzzle + Dilemme simultané)

- **Objectif :** trouver et soumettre la séquence exacte de **4 رموز** parmi 8 (`☥ ✦ ☢ ✧ ◆ ★ ● ▲`)
  avant la fin des **5 tours**.
- **Solution côté serveur uniquement :** jamais exposée dans la projection ni dans les logs publics.
- **Indice de départ individuel (Victor) :** Victor connaît d'entrée un indice exact
  (« رمزان من الرموز الأربعة متطابقان في الحل الصحيح »), ce qui rend la résolution en solo possible.
- **Indices privés des NPC (échange dynamique via `POST /games/{id}/talk`) :**
  - **لينا (Lena)** : indice VRAI sur la position 1 (`☥`). Refuse sans preuve ; partage après échange
    (`offer_clue`), promesse tenue ou confiance élevée.
  - **إيما (Emma)** : indice VRAI sur la position 2 (identique à la position 1). Partage si elle
    se souvient d'une coopération ou voit de la bonne volonté, refuse après ≥ 2 trahisons.
  - **أدريان (Adrian)** : peut **tromper** (`☢` en position 3) lorsque la confiance est faible, ou
    partager son indice VRAI sur la position 4 (`◆`) sous fort levier / réciprocité. Le drapeau de
    tromperie reste **strictement côté serveur**.
- **Retour déductif (Mastermind) :** chaque tentative erronée renvoie `{exact, misplaced}` et
  s'ajoute immédiatement au journal de déduction (`attempts_history`).
- **Synchronisation temps réel :** `/talk` retourne `projection` et diffuse `state.updated` via
  WebSocket pour que le carnet d'indices se mette à jour instantanément.
- **Vote simultané secret :** chaque tour, chaque compétiteur choisit `cooperate` / `keep_reward` /
  `abstain` (votes cachés jusqu'à la résolution de l'étage). Si ≥ 2 coopèrent le même tour :
  rapport +5 entre coopérants, et chaque `keep_reward` gagne **+2 CR une seule fois** sur l'étage.
- **Engagements formels (`COOPERATE_NEXT`) :** résolus au tour suivant (tenu : +15 confiance,
  rompu : −35 confiance / +25 hostilité, D06).
- **Succès / pénalités :**
  - Bonne séquence : porte ouverte (`solver_id`), **+3 CR** de bonus au résolveur, transition normale
    vers l'étage 4.
  - 3 tentatives erronées : pénalité unique **−10 سلامة** pour Victor.
  - Expiration tour 5 : **−10 سلامة** pour chaque actif n'ayant pas déjà subi la pénalité, puis
    transition normale vers l'étage 4.

## Étage 4 — سوق الطاقة والمفاعل (Marché, inventaire utilisable et réacteur)

- **Objectif :** atteindre `deposited >= required_cells` (3 par défaut) avant la fin des **8 tours**.
- **Catalogue du marché (stock partagé fini, prix autoritaires) :**
  - `energy_cell` (**3 CR**, stock 5) : consommable via `deposit_energy` pour alimenter le réacteur.
  - `repair_kit` (**4 CR**, stock 4) : consommable via `use_repair_kit`, réduit `required_cells` de 1
    (minimum 1) et peut valider immédiatement le réacteur si `deposited >= required_cells`.
  - `confidential_document` (**2 CR**, stock 2) : consultable via modale dédiée / `inspect_document` ;
    ne contient **que des faits déjà publics** (D08, zéro fuite de secret).
  - `protection_token` (**5 CR**, stock 4) : consommé automatiquement à l'expiration (tour 8) pour
    **bloquer la pénalité −20 سلامة** du porteur.
- **Synchronisation inventaire :** chaque achat met à jour de façon atomique `char.inventory` et
  `state.inventory` (ainsi que `char.energy_cells` pour les cellules).
- **Engagements de dépôt (`DEPOSIT_PLEDGE`) :** résolus via `apply_commitment_outcome` (D06) avec
  réelles conséquences de confiance et mémoire.
- **Clairance individuelle et handoff vers l'étage 5 :**
  La complétion du réacteur **n'accorde pas** automatiquement la clairance à tous les compétiteurs :
  - `reactor_contributor` (`cleared: true`) : réacteur rempli **et** contribution directe (`deposited_cells >= 1` ou `repair_kits_used >= 1`).
  - `document_clearance` (`cleared: true`) : détention ou inspection d'une `confidential_document`.
  - `token_clearance` (`cleared: true`) : détention d'un `protection_token` lors d'un succès sans contribution.
  - `protected_emergency_exit` (`cleared: true`) : échec au tour 8 mais protégé par `protection_token` (0 dégât).
  - `not_cleared_no_contribution` (`cleared: false`) : réacteur complété par d'autres, aucune contribution ni document ni jeton.
  - `emergency_exit` (`cleared: false`) : échec au tour 8 sans jeton ni document (**−20 سلامة**).

## Contrats UI (Desktop & Mobile)

- Desktop (`1280×720`) : barre HUD supérieure, scène Phaser dégagée, panneau de dialogue dédié,
  dock inférieur en 3 cartes, modale d'énigme compacte à 2 colonnes (indices + symboles + historique).
- Mobile (`390×844`) : onglets de section dans le dock, pavé directionnel tactile (`dir="ltr"`),
  déplacement au tap sur la carte, modale d'énigme adaptée sans débordement horizontal/vertical.
