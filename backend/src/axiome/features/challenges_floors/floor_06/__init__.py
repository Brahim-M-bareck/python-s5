"""Étage 6 — « La Pénurie » (protection_allocation).

Organisation du paquet (une responsabilité par fichier) :

    config.py      les nombres de `AXIOME-docs/content/floors/floor_06.yaml`
    actions.py     les identifiants des actions
    state.py       les données d'une partie, sans aucune règle
    rules.py       stock, fonds, jetons, attributions, clôture et pénalité
    agents.py      les décisions de Victor, Lena, Adrian et Emma
    narrative.py   tous les textes français de l'étage
    engine.py      le chef d'orchestre : propose les actions, joue le tour
    projection.py  ce que le joueur a le droit de voir
    handoff.py     ce que l'étage 6 laisse à l'étage 7

Sens des dépendances : engine -> rules/agents -> state. Ce paquet n'importe aucun autre étage :
ce qui vient de l'étage 5 arrive déjà converti par `session/floors.py`.
"""

from .engine import FloorSixGame

__all__ = ["FloorSixGame"]
