# AXIOME — Bibliographie vérifiée

Consultation : **1er janvier 2027**. Les URL ci-dessous ont répondu avec succès lors du contrôle HTTP de rédaction. Cette vérification confirme leur accessibilité et leur provenance, pas l'exécution d'un benchmark. Les documentations évolutives peuvent afficher une version différente des dépendances verrouillées du dépôt.

## 1. Références techniques

**Tableau B1 — Références officielles et portée**

| Réf. | Auteur ou éditeur ; document | URL vérifiée | Usage dans le rapport |
|---|---|---|---|
| R1 | Python Software Foundation, documentation Python 3.13 | https://docs.python.org/3.13/ | Langage, dataclasses, protocoles, exceptions et bibliothèque standard |
| R2 | Équipe FastAPI, documentation officielle | https://fastapi.tiangolo.com/ | Routes, dépendances, validation, ASGI et choix du framework |
| R3 | Équipe Pydantic, modèles | https://docs.pydantic.dev/latest/concepts/models/ | Validation, conversions et configuration des modèles |
| R4 | Django Software Foundation, Django 5.2 et support asynchrone | https://docs.djangoproject.com/en/5.2/ ; https://docs.djangoproject.com/en/5.2/topics/async/ | Comparaison documentée ; cette version n'est pas installée dans AXIOME |
| R5 | Pallets, documentation Flask | https://flask.palletsprojects.com/en/stable/ | Comparaison du microframework et de son modèle d'extension |
| R6 | Équipe Uvicorn, documentation | https://uvicorn.dev/ | Serveur ASGI ; l'ancien domaine `www.uvicorn.org` n'était pas résolu lors du contrôle |
| R7 | PostgreSQL Global Development Group, PostgreSQL 17 et JSON | https://www.postgresql.org/docs/17/ ; https://www.postgresql.org/docs/17/datatype-json.html | JSONB, contraintes et persistance relationnelle |
| R8 | Projet psycopg, documentation psycopg 3 | https://www.psycopg.org/psycopg3/docs/ | Pilote PostgreSQL et paramètres SQL |
| R9 | Équipe React, documentation et référence | https://react.dev/ ; https://react.dev/reference/react | Composants, état et intégration du client |
| R10 | Équipe Phaser, documentation | https://docs.phaser.io/ | Scènes et moteur 2D ; la page commerciale `phaser.io` répondait 403, non utilisée comme preuve |
| R11 | Microsoft, TypeScript ; équipes Vite et Vitest | https://www.typescriptlang.org/docs/ ; https://vite.dev/guide/ ; https://vitest.dev/ | Typage statique, construction et tests du client |
| R12 | Équipes pytest, Astral et ESLint | https://docs.pytest.org/en/stable/ ; https://docs.astral.sh/ruff/ ; https://eslint.org/docs/latest/ | Tests et contrôles statiques |
| R13 | IETF, RFC 9110, HTTP Semantics, 2022 ; RFC 8259, JSON, 2017 ; RFC 6455, WebSocket, 2011 | https://www.rfc-editor.org/rfc/rfc9110.html ; https://www.rfc-editor.org/rfc/rfc8259.html ; https://www.rfc-editor.org/rfc/rfc6455.html | Méthodes HTTP, formats et distinction REST/WebSocket |
| R14 | OWASP Foundation, Cheat Sheet Series | https://cheatsheetseries.owasp.org/ | Analyse défensive de validation, accès et exposition des données |
| R15 | W3C, WCAG 2.2, référence rapide | https://www.w3.org/WAI/WCAG22/quickref/ | Accessibilité comme objectif de qualification, non comme certification acquise |
| R16 | Docker, documentation Compose | https://docs.docker.com/compose/ | Configuration multi-services et exploitation locale |

## 2. Références complémentaires consultées

- Python : [dataclasses](https://docs.python.org/3.13/library/dataclasses.html), [typing](https://docs.python.org/3.13/library/typing.html), [secrets](https://docs.python.org/3.13/library/secrets.html), [hmac](https://docs.python.org/3.13/library/hmac.html), [hashlib](https://docs.python.org/3.13/library/hashlib.html), [asyncio](https://docs.python.org/3.13/library/asyncio.html).
- FastAPI : [corps de requêtes](https://fastapi.tiangolo.com/tutorial/body/), [CORS](https://fastapi.tiangolo.com/tutorial/cors/), [erreurs](https://fastapi.tiangolo.com/tutorial/handling-errors/).
- SQLAlchemy : https://docs.sqlalchemy.org/en/20/ ; Alembic : https://alembic.sqlalchemy.org/en/latest/. Ces références expliquent les outils déclarés, sans attester leur utilisation effective comme ORM dans le projet.
- MDN : [Web Audio](https://developer.mozilla.org/fr/docs/Web/API/Web_Audio_API), [WebSocket](https://developer.mozilla.org/fr/docs/Web/API/WebSockets_API), [CORS](https://developer.mozilla.org/en-US/docs/Web/HTTP/CORS).
- OpenAI, contrat Chat Completions : https://platform.openai.com/docs/api-reference/chat/create. Référence d'interface compatible, sans affirmer que le fournisseur de production est arrêté.
- JSON Schema : https://json-schema.org/ ; bibliothèque Python : https://python-jsonschema.readthedocs.io/en/stable/.
- Commits conventionnels : https://www.conventionalcommits.org/fr/v1.0.0/.

## 3. Sources internes primaires

Les chemins suivants sont relatifs à la racine du dépôt, à `edbd7f9`.

**Tableau B2 — Sources internes et autorité**

| Source | Rôle |
|---|---|
| `docs/Cahier-des-charges-jeu-2d.md` | Exigences et critères d'acceptation |
| `docs/DECISIONS_APPROVED.md` | Arbitrages D01–D17 et décisions complémentaires |
| `AGENTS.md` | Architecture, confidentialité, collaboration et propriété des fichiers |
| `docs/specs/FLOOR-CONTRACT.md` | Forme des moteurs, contrats actuels et futurs |
| `docs/phases/README.md` | Organisation des travaux et statuts déclarés |
| `AXIOME-docs/docs/{GDD,NARRATIVE,API,AI-SPEC,SECURITY,TEST-PLAN}.md` | Conception cible, non preuve d'implémentation |
| `AXIOME-docs/content/` et `contracts/` | Catalogue et schémas documentaires |
| `AXIOME-docs/database/schema.sql` | DDL de conception, neuf tables |
| `AXIOME — السيناريو المحسّن.pdf` | Scénario amélioré ; divergences avec le référentiel signalées |
| `backend/src/axiome/` et `backend/tests/` | Source principale des constats Python et tests |
| `frontend/src/`, `frontend/tests/`, manifestes et CI | Source des constats client et chaîne de vérification |

## 4. Limites bibliographiques

Aucune supériorité chiffrée d'un framework n'est attribuée à une documentation générale. Aucun taux de validité LLM, résultat de charge ou pourcentage de couverture n'est importé d'un essai tiers. Les documents internes obsolètes sont confrontés au code, et non recopiés comme descriptions actuelles. La recherche externe se limite aux concepts techniques utiles à l'analyse de cette réalisation.
