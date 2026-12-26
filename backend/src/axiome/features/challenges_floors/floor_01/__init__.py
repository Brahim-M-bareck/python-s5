"""Étage 1 — « Le Réveil ».

Organisation du paquet (une responsabilité par fichier) :

    config.py      les nombres de l'équilibrage (points, tours, seuils des agents)
    actions.py     les noms des actions, partagés par tous les fichiers
    state.py       les données d'une partie, sans aucune règle
    wrist.py       règles du défi 1 : « Le poignet »
    door.py        règles du défi 2 : « La porte »
    agents.py      les décisions de Victor, Lena, Adrian et Emma
    narrative.py   tous les textes français du scénario
    engine.py      le chef d'orchestre : propose les actions, enchaîne les tours
    projection.py  ce que le joueur a le droit de voir (jamais les secrets)

Sens des dépendances : engine -> règles -> state. Les routes HTTP et la sauvegarde sont
dans le paquet voisin `session`. Les règles n'importent jamais FastAPI : elles se testent
sans serveur.
"""
