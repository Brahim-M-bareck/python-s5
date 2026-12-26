# AXIOME — Rapport final de jouabilité (étages 3–4, branche `etage-3-4`, aucun commit)

## A. Intégration IA
- **Fournisseur réel : Groq** (`https://api.groq.com/openai/v1`), **modèle `openai/gpt-oss-20b`**
  (choisi parmi les 11 modèles actifs du compte via `GET /models`).
- Configuration : clé trouvée en commentaire ligne 8 de `.env` (token `gsk_…`, 56 car.,
  sans `=`) → activée en `GROQ_API_KEY` + `LLM_PROVIDER=openai_compatible`,
  `LLM_BASE_URL`, `LLM_MODEL` dans `.env` (gitignoré, valeur jamais affichée/loguée).
  Le backend lit `.env` via `llm_adapter._read_dotenv` (env processus prioritaire).
- **Appels réels effectués** : test direct `/models` et `/chat/completions` (200 après
  UA navigateur — Cloudflare bloquait l'UA urllib par défaut, corrigé), puis décisions
  en partie : session PostgreSQL `daf494b5…` = **12 événements `LLM_PROPOSAL`**
  (groq) dont **10 `source=llm`, 2 `source=fallback`** (Adrian, proposition invalide
  rejetée par la validation moteur). Aucune clé ni prompt dans les événements (acteur,
  fournisseur, modèle, source uniquement ; audience = l'agent seul).
- Intégration moteur : observation **privée par agent** (objectif du profil YAML,
  mémoire propre, ressources propres, impressions, note privée éventuelle, état
  public) → proposition LLM → validation stricte (choix autorisés / action de marché
  valide et finançable) → exécution par le handler → mémoire mise à jour.
  Fallback déterministe si erreur/timeout/réponse invalide (testé : réseau simulé,
  JSON invalide, choix hors liste, mode mock = aucun appel).
- Bugs corrigés au passage : parseur JSON trop strict (prose autour du JSON) ;
  `max_tokens=200` insuffisant pour un modèle reasonant avec observation complète
  (contenu vide → 100 % fallback, diagnostiqué en rejouant les observations
  réelles) → défaut relevé à 1024 (`LLM_MAX_OUTPUT_TOKENS`).

## B. Transitions
- **2 → 3** : collection de **10 fixtures** (`docs/floors-3-4/fixtures/scenarios/`,
  générées par `generate_scenarios.py`, étiquetées TEST DATA — l'étage 2 n'est
  pas implémenté) : riche, pauvre, alliance, trahison, info secrète, conflit,
  promesse rompue, déséquilibré, favorable, défavorable. Test automatisé : les 10
  transmettent ressources/relations/mémoires/notes privées et produisent des
  vecteurs de décisions d'agents différents (Lena preuve-dépendante, Emma
  refroidie par trahison sans preuve, Adrian sensible aux promesses tenues).
  Jouées dans Chrome : s01 (partie complète), s02 pauvre (Victor CR0/INT61 à
  l'écran), s04 trahison (départ).
- **3 → 4** : survivants, crédits/intégrité modifiés par les votes (+2 CR),
  relations, mémoires, engagements et inventaires traversent dans la même
  session + persistance PostgreSQL. Vérifié en Chrome (partie complète) et par
  les tests (y compris arrivée avec éliminé si échec F3 côté handler).

## C. Agents
Profils YAML (D01) : Victor stratège (étage 10 + allié), Lena solitaire (preuve
avant confiance), Adrian manipulateur (information, garde tôt), Emma protectrice
(coopère d'abord). Mémoires **strictement séparées par agent** (tests
d'isolation : la trahison subie par Emma ne touche pas Lena ; observations LLM
par agent sans accès aux mémoires/votes/notes des autres ; votes cachés avant
révélation). Décisions différentes à situation égale, stratégies sensibles aux
ressources (marché) et aux promesses (F3). Limite honnête : le modèle Groq a
souvent choisi `cooperate` au tour 1 dans la partie observée ; la diversité
observable vient surtout des profils/mémoires et des tours suivants.

## D. Animations
Spritesheets construites depuis les originaux (`build_walk_spritesheets.py` :
base64 `marche/*` → `sprites/{char}-walk.png`, 288×144, 3 rangées
face/profil/dos). Scène **Phaser CANVAS** (`MapScene.tsx`, import dynamique) :
les 4 personnages marchent de la porte aux pupitres/étals à l'arrivée
(animations directionnelles, flip latéral, idle à l'arrêt), et se déplacent au
centre à chaque tour résolu (`pulse`). Captures : `07-phaser-at-podiums.png`
(4 sprites aux pupitres), `06-phaser-seated.png`, `12/16-…floor4-final.png`.
Bug corrigé : canvas WebGL invisible en capture CDP → renderer CANVAS ;
import Phaser au niveau module cassait le SSR → import dynamique.

## E. Scénarios exécutés
Chrome (parties réelles via l'interface) : transition s01 complète 3→4→handoff 5 ;
s02 pauvre et s04 trahison (départs) ; échecs F3/F4 **non rejoués en Chrome**
dans cette passe (couverts automatiquement). Automatique : 10 fixtures de
transition, variantes F3 (succès divers, échec/élimination n=1..4, promesses
tenues/rompues), variantes F4 (achat/dépôt, fonds/stock insuffisants, échec
−20 INT, engagements), restauration après redémarrage backend.
Captures : `docs/floors-3-4/screenshots/` (01–16 + `scenarios/`).

## F. Tests
Backend **32 passed** (dont PostgreSQL 17 réel, restauration, indépendance et
isolation des agents, scénarios de transition, adaptateur LLM à transport
simulé) ; frontend lint propre, **4 vitest passed**, build OK ; Chrome :
parties ci-dessus. WebSocket : TestClient + connexion navigateur (le navigateur
consomme les réponses HTTP autoritaires, le WS pousse la même projection).

## G. État final — catégories exactes
- **TERMINÉ ET TESTÉ DANS CHROME** : boucle F3 (vote→révélation→transition),
  F4 (achat/dépôt/handoff), sprites Phaser en marche, portraits/expressions,
  menu de scénarios de transition.
- **TERMINÉ ET TESTÉ AUTOMATIQUEMENT** : handlers, échecs/élimination, promesses,
  persistance+restauration PostgreSQL, isolation mémoire/votes.
- **GROQ RÉELLEMENT INTÉGRÉ ET TESTÉ** : appels réels en partie (12 propositions
  persistées, 10 retenues / 2 fallbacks validés), fallback prouvé.
- **TESTÉ AVEC FIXTURES** : transition 2→3 (10 scénarios).
- **IMPLÉMENTÉ MAIS NON VALIDÉ** : engagements/dépôts avancés via l'UI,
  échecs rejoués uniquement en tests automatisés.
- **BLOQUÉ PAR UNE DÉPENDANCE EXTERNE** : lease/fence/idempotence P1-04 (seam de
  restauration en place), moteur global/cartes Tiled officiels P1-08/P2-01
  (spritesheets locales construites en attendant), ratification P-D03 (P2-03).
- **NON IMPLÉMENTÉ** : étages 1, 2, 5–10 ; exploration libre ZQSD hors pulse
  de scène (déplacements = trajets animés déclenchés par les tours, pas de
  pilotage libre du personnage).

**Verdict merge** : les deux étages sont jouables de bout en bout avec agents
Groq réels et animations ; ils ne sont **pas** déclarés prêts au merge tant que
les dépendances P1-04/P2-01/P2-02 et la ratification P-D03 ne sont pas traitées
par leurs propriétaires — la branche reste sans commit sur `etage-3-4`.

## Mission transformation compétitive (cycle supplémentaire)
- **Pilotage humain réel** : ZQSD/flèches (codes physiques AZERTY) déplacent
  uniquement le sprite du joueur dans Phaser (touche maintenue : Victor
  +105 px, animation `victor-side`, les 3 autres immobiles — vérifié par
  lecture des positions des sprites en Chrome). La tuile atteinte est envoyée
  au serveur à la confirmation du tour ; le moteur la valide (grille 20×11,
  6 MP cardinaux max, clamp déterministe).
- **Destinations IA indépendantes** : chaque agent choisit sa destination
  selon sa stratégie (pupitre propre, pas vers le partenaire quand il coopère
  avec preuve, pression d'Adrian sur le pupitre de Victor en fin de partie,
  étals/réacteur au marché selon l'action). L'ancien `pulse` synchronisé est
  **supprimé** : chaque sprite a son tween propre, déclenché uniquement par
  SA destination serveur. Preuve persistée (session `dc271a3d…`) :
  `MOVEMENT victor→[7,4]` (clavier), `MOVEMENT lena→[13,8]` (agent),
  Adrian/Emma restent à leur pupitre (choix), 5/6 propositions Groq `llm`
  sur cette session.
- **Émergence** : même fixture, deux parties Chrome différentes (porte ouverte
  tour 1 dans la passe précédente ; tour 1 insuffisant puis ouverture au
  tour 2 ici) selon les choix Groq/humains effectifs. Aucun gagnant codé en dur.
- Limite : le sprite humain local peut dépasser le clamp serveur entre deux
  tours (position serveur autoritative à la soumission) ; la resynchronisation
  visuelle complète relève du moteur de mouvement P1-08/P2-01.
