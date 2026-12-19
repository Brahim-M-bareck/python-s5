# Coordination, coûts et reprise — contrat de conception 1.1

Monolithe modulaire, API et worker séparés, PostgreSQL comme file durable et journal. Aucun broker supplémentaire pour la cible initiale. Notifications facultatives ; polling borné comme récupération fiable.

## Acceptation idempotente
1. Authentifier session et partie ; valider et normaliser le JSON (types stricts, pas de NaN, clés ordonnées, UTF-8, représentation numérique définie).
2. Verrou `games`. Chercher `(game_id,idempotency_key)` **avant** rejet de phase/version. Même payload canonique : rendre l'ACK enregistré, même après DONE ; autre payload : 409.
3. Nouvelle intention : vérifier PLANNING/version/légalité connue, créer job et ACK immuable, passer RESOLVING. `accepted_at` et `decision_deadline_at` fixés ici.
4. Commit avant 202. Après timeout réseau, rejouer la même clé. L'ACK est historique ; GET indique l'état courant.

La canonicalisation inclut version et plan, exclut la clé elle-même ; tests sur clés, Unicode et nombres. Limiter la taille avant parsing. La création n'est pas idempotente dans le contrat MVP : ne pas la rejouer automatiquement après réponse perdue ; partie orpheline possible, rétention D15.

## Deadline, lease et fencing
- Deadline : `accepted_at + 15 s`, files de jobs et quotas incluses. Aucun retry automatique de décision dans la première version.
- Claim court `SKIP LOCKED`, incrément atomique de `fence`, `lease_until`, `claim_count`. Lease candidat 45 s : possession, pas réflexion supplémentaire.
- Renouvellement par fence courant seulement. Claims bornés par `max_claims` opérationnel ; pas de renouvellement infini après erreur déterministe.
- Reprise : nouveau fence ; réutiliser uniquement un résultat provisoire validé correspondant au même job/rôle/versions. Sinon attendre la deadline restante ou replier. Aucun second envoi automatique si une tentative existe déjà.
- Réponse tardive/périmée : comptabilisable, jamais exécutable. Annulation locale ≠ arrêt ou non-facturation fournisseur.
- En service disponible, sélectionner le repli à la deadline ; commit/rendu mesurés séparément. Crash worker/DB : SLO distinct à ratifier D14, aucune garantie universelle de 15 s.

## Erreurs et reprise contrôlée
`PENDING → RUNNING → DONE`. Erreur transitoire bornée : retour PENDING sans nouvelle deadline ; erreur permanente ou limite de claims : ERROR. ERROR réserve toujours le tour et interdit une nouvelle intention humaine.

Erreur LLM/quota/JSON/action interdite : repli individuel. Exception de handler/invariant/contenu absent : rollback et ERROR, code générique au client. Une intervention journalisée remet le **même job** en PENDING après correction compatible. Ne jamais changer plan accepté ou versions épinglées pour contourner une erreur. Une migration de règles est explicite et soumise à approbation.

Enregistrer ERROR dans une transaction courte après rollback métier ; retenter cette écriture si DB indisponible. Verrous de finalisation : `games`, puis `turn_jobs`. Le claim relâche son verrou job avant toute acquisition de `games`. Aucun verrou pendant réseau.

## Commit unique
Vérifier fence, lease non expiré, expected_version, phase. Insérer décisions retenues, événements internes et audiences figées, événements publics contigus, snapshot/version suivante ; finir job. `state.updated` est le dernier événement public du tour et son cursor est sa propre séquence. Tout ou rien.

## Tentatives et budget LLM
`llm_attempts` opérationnel est distinct de `turn_decisions`. Réserver une estimation conservative avant envoi, en transaction sous verrou de budget ; vérifier plafond par partie, quota fournisseur et places globales. Un sémaphore par worker est insuffisant.

États : RESERVED, SENT, SUCCEEDED, FAILED, TIMED_OUT, UNKNOWN. UNKNOWN signifie résultat/facturation incertains après crash. Garder la réservation jusqu'au rapprochement ou à une politique conservative explicite. L'envoi externe ne peut être atomique avec PostgreSQL : cette incertitude est tracée, pas masquée.

Tentative : attempt_id, job, rôle, modèle, versions prompt/projection, fence, estimation, tarif versionné. Calculer le budget sous verrou à partir des tentatives, ou projection transactionnelle réconciliable. Une réponse peut mettre à jour l'usage après perte du fence sans devenir exécutable. Un envoi automatique maximum par (job,rôle) ; le résumé MVP est déterministe et ne consomme aucun appel.

Algorithme de réservation proposé sans broker : verrou transactionnel PostgreSQL consultatif par clé fournisseur stable (configuration serveur commune), puis verrou de partie ; compter toutes les tentatives dont `capacity_released_at` est nul, et les réservations requêtes/tokens dans la fenêtre de quota fournisseur. Le plafond de tokens inclut entrée comptée et sortie maximale. Insérer la réservation seulement si tous les plafonds passent. Tous les workers utilisent ces mêmes verrous et configuration ; pas de verrou pendant l'appel.

La capacité et la finance sont distinctes : TIMED_OUT/UNKNOWN ne libèrent pas une place sans confirmation de fin fournisseur, borne contractuelle de traitement ou intervention tracée. Une réservation financière reste comptée tant que actual_cost est inconnu ; budget consommé = somme des coûts réels connus et réservations restantes, dans une même devise configurée. Ne pas additionner des devises différentes. Des places incertaines peuvent provoquer des replis jusqu'au rapprochement : alerte requise, pas de dépassement silencieux. Les limites de quotas exactes dépendent du fournisseur D16.

## Reconnexion et frontend
WS : authentifier, s'abonner, capturer watermark, rejouer jusqu'au watermark puis séquences supérieures en ordre. Dédupliquer ; notifications non durables. Curseur futur : CURSOR_INVALID puis GET ; ancien encore retenu : replay paginé ; purgé : RESYNC_REQUIRED, snapshot cohérent puis historique disponible.

GET fournit projection + cursor au même point de lecture. Signaux transitoires sans cursor. Bufferiser le tour jusqu'à `state.updated`, appliquer l'état atomiquement et animer les mouvements autorisés. Après reprise, l'animation passée peut être omise ; l'historique durable reste accessible, aucun effet métier rejoué.

`phase` évolue sans `state_version` ; `coordination_version` augmente lors des changements de phase/statut. Un ancien état de coordination ne réactive pas la confirmation. Deux onglets lisent ; une seule intention gagne par version.

## Observabilité
Mesures séparées : attente job/quota, fournisseur, validation, moteur, commit, publication, rendu. Compteurs : claims, leases expirés, fence rejetés, ERROR, réponses tardives, UNKNOWN, repli par cause. Alertes sur ancienneté des jobs et absence de progression ; health HTTP seul insuffisant.
