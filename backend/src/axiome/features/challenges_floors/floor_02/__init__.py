"""Étage 2 — « Les Secrets ».

Même organisation que l'étage 1, une responsabilité par fichier :

    config.py      les nombres de l'équilibrage
    actions.py     les identifiants des actions, partagés par tous les fichiers
    documents.py   les six documents du bureau et la fabrication des faux
    state.py       les données de la partie, et ce qui arrive de l'étage 1
    dossier.py     règles du défi 1 : « Le dossier »
    desk.py        règles du défi 2 : « Le bureau »
    vote.py        le vote secret en cas d'échec
    agents.py      les décisions de Victor, Lena, Adrian et Emma
    grammar.py     les accords en français, partagés par tous les textes
    narrative.py   les textes de l'écran : règles, documents, actions et bilan
    lines.py       les répliques des personnages, et rien d'autre
    dialogue.py    qui parle, et quelle variante est dite
    scenes.py      les scènes : ouverture, éveil du bureau, vote et photographie
    engine.py      le chef d'orchestre
    projection.py  ce que le joueur a le droit de voir

Énigme de l'étage : les vrais documents parlent de CINQ personnes, les faux de QUATRE.
Le jeu ne l'explique jamais ; la pièce le suggère (cinq chaises, cinq traces de café).
"""
