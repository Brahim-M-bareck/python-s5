# Roadmap révisée — jalons conditionnels

**Huit semaines n'est pas un engagement validé.** D16 requiert effectif, disponibilité, compétences, responsable design/assets, machine cible, hébergement, fournisseur/quota et budget. Les dix étages restent dans le périmètre final ; neuf ne bloquent pas la première tranche jouable.

| Jalon | Dépendances | Sortie vérifiable |
|---|---|---|
| J0 — décisions et contrats | CDC, audit | D01–D17 traitées selon périmètre ; contrats cohérents ; aucune règle changée implicitement |
| J1 — fondations techniques | J0 technique | moteur pur, mock, premier handler, migrations et tests d'invariants |
| J2 — boucle intégrée | J1, carte pilote | API/worker/DB + React/Phaser, quatre personnages et tour complet |
| J3 — MVP étage 3 | J2, décisions fonctionnelles MVP | parcours MVP M01–M12, vraie API LLM, reprise et mesure de charge |
| J4 — contenu 1–5 | J3 accepté | handlers/cartes testés, connaissances différentes et progression |
| J5 — contenu 6–10 | J4, règles preuves/objectifs | dix étages, preuves, fin, objectifs vérifiables |
| J6 — qualification | J5 | équilibrage, performances, restauration, couverture ≥70 %, E2E complet |
| J7 — livraison | J6 | Docker, installation, assets licenciés, rapport et application fonctionnelle |

Chemin critique : ratification → contrats → moteur/handler → transaction/reprise → intégration 2D → MVP → contenu complet → qualification. UI sur fixtures, assets et passerelle peuvent avancer en parallèle quand leurs contrats sont stabilisés. Aucun agent supplémentaire ni microservice requis.

Replanifier après J3 à partir de mesures de temps par carte/handler, qualité IA, coûts et défauts. Les preuves, permissions et votes avancés ne sont pas des simples variantes du dilemme. Réserver explicitement intégration, playtests, corrections, documentation et restauration ; ne pas les concentrer sur une dernière semaine.

Responsables à nommer : moteur/design, backend/exploitation, IA/mémoire, React/Phaser, cartes/assets, QA. Une personne peut couvrir plusieurs rôles, mais sa capacité ne doit pas être comptée plusieurs fois. PR courtes, revues, validation documentaire et tests pertinents ; démonstration à chaque jalon.

Livrables finaux inchangés : backend FastAPI + worker, moteur/agents, frontend React/Phaser, PostgreSQL/migrations, dix cartes et défis, assets, Docker, tests, documentation et application. Cette révision ne contient aucune de ces implémentations.
