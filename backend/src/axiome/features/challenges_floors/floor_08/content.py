"""Contenu français fixe approuvé par le propriétaire, 2027-01-01.

Serveur seulement. Ni mémoire d'agent, ni objectif secret, ni récit d'actes supposés.
Les traductions sont dans translations/floor_08.py, jamais dans le client ou les assets.
"""

from dataclasses import dataclass

CONTENT_VERSION = "f08_dossiers_v1"


@dataclass(frozen=True)
class Dossier:
    owner: str
    station_id: str
    fragment: str
    title: str
    paragraphs: tuple[str, ...]


DOSSIERS = (
    Dossier(
        "victor", "station_victor", "But : prédire les choix sociaux.",
        "Les limites de la prévision",
        (
            "Consentement enregistré : Victor a accepté de participer à une étude des décisions "
            "de coopération, fondée sur son expérience passée d'analyste. La description fournie "
            "portait sur la comparaison des plans des participants et de leurs résultats dans "
            "une simulation limitée.",
            "Ce que révèle le dossier : la Fondation Axiome a étendu l'observation à la manière "
            "dont le participant réévalue les autres lorsque ses informations sont incomplètes "
            "et leurs promesses incertaines. Cette extension n'était pas couverte par le "
            "consentement enregistré.",
            "Conclusion : l'étude ne mesurait pas seulement la précision de son plan ; elle "
            "examinait ce qui arrive à sa confiance lorsque le plan ne suffit plus à expliquer "
            "les autres.",
        ),
    ),
    Dossier(
        "lena", "station_lena", "Les promesses sont journalisées.", "Les limites de l'autonomie",
        (
            "Consentement enregistré : Lena a accepté une évaluation technique comprenant la "
            "résolution de problèmes et l'échange d'informations au besoin. Son consentement "
            "n'incluait pas l'utilisation de son expérience passée de la trahison pour concevoir "
            "les situations de test.",
            "Ce que révèle le dossier : la Fondation Axiome a inclus cette expérience parmi "
            "les motifs de sa sélection et a lié l'étude de son autonomie à des situations où "
            "les informations des autres deviennent nécessaires. Elle a aussi enregistré les "
            "promesses échangées pour les comparer aux actes ultérieurs, au-delà du cadre "
            "qui lui avait été présenté.",
            "Conclusion : la question n'était pas seulement de savoir si elle pouvait agir "
            "seule, mais quand elle accepterait de dépendre de quelqu'un d'autre et ce qui "
            "la ferait reculer.",
        ),
    ),
    Dossier(
        "adrian", "station_adrian", "Consentement initial limité.", "Les limites de l'influence",
        (
            "Consentement enregistré : Adrian a accepté de participer à une simulation de "
            "négociation étudiant les façons de présenter l'information et de construire "
            "des accords. Son consentement concernait cette simulation précise.",
            "Ce que révèle le dossier : la Fondation Axiome a étendu l'analyse aux effets "
            "de la négociation sur les relations entre participants et à l'écart entre ce "
            "qui est dit et ce que l'autre comprend. Le consentement enregistré n'autorise "
            "pas cet usage plus large.",
            "Conclusion : l'intérêt de la Fondation pour l'influence ne prouve pas qu'Adrian "
            "ait trompé qui que ce soit. Ce dossier documente un dépassement du consentement, "
            "pas une condamnation de son titulaire.",
        ),
    ),
    Dossier(
        "emma", "station_emma", "Le système compare comportements et principes.",
        "Les limites du soin",
        (
            "Consentement enregistré : Emma a accepté une étude sur la coopération et la "
            "réponse aux demandes d'aide, fondée sur son expérience médicale. Son consentement "
            "n'incluait pas l'utilisation de son sens des responsabilités envers les autres "
            "comme moyen de pression.",
            "Ce que révèle le dossier : la Fondation Axiome a intégré des situations où "
            "la protection de soi entre en conflit avec l'aide aux autres parmi ses outils "
            "de comparaison des principes et des comportements. Ce type de pression "
            "n'était pas expliqué dans le consentement enregistré.",
            "Conclusion : la Fondation n'observait pas seulement l'aide apportée ; elle "
            "étudiait aussi le coût que la participante pourrait accepter pour rester "
            "fidèle à ses principes.",
        ),
    ),
)

BY_OWNER = {d.owner: d for d in DOSSIERS}
BY_STATION = {d.station_id: d for d in DOSSIERS}
