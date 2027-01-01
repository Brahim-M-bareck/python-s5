"""Les versions anglaise et arabe de toutes les phrases du serveur.

Chaque ligne donne une phrase française, puis sa traduction anglaise, puis l'arabe. Le français
doit être recopié exactement depuis le fichier d'origine : c'est la clé. Les trous comme
« {name} » et les choix comme « [you:masculin|féminin] » sont expliqués dans `common/text.py`.

    common.py     les personnages et les mots partagés
    floor_01.py   l'étage 1
    floor_02.py   l'étage 2
    floor_03.py   l'étage 3 (indices et échanges d'indices)
    floor_05.py   l'étage 5
    floor_06.py   l'étage 6
    social.py     les négociations des étages 3-4

Pour ajouter un étage, on ajoute son fichier ici. Les tests signalent toute phrase oubliée.
"""

from . import common, floor_01, floor_02, floor_03, floor_05, floor_06, floor_07, floor_08, social

DICTIONARIES = (
    common.TEXTS,
    floor_01.TEXTS,
    floor_02.TEXTS,
    floor_03.TEXTS,
    floor_05.TEXTS,
    floor_06.TEXTS,
    floor_07.TEXTS,
    floor_08.TEXTS,
    social.TEXTS,
)
