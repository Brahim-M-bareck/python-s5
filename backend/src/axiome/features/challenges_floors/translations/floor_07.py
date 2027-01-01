"""Traductions du Tribunal ; les impératifs neutres évitent les accords implicites."""

from ..common.translate import Translations

TEXTS: Translations = {
    "Tours 1 à {last} : présenter une preuve connue. Tour {turn} : accuser sur preuve publique "
    "ou s'abstenir. Une voix par survivant ; la majorité absolue décide.": (
        "Turns 1 to {last}: present known evidence. Turn {turn}: accuse using public evidence "
        "or abstain. One vote per survivor; an absolute majority decides.",
        "الأدوار من 1 إلى {last}: عرض دليل معروف. الدور {turn}: الاتهام بدليل معلن أو الامتناع. "
        "صوت واحد لكل ناجٍ؛ الأغلبية المطلقة تحسم القرار.",
    ),
    "La personne condamnée perd {integrity} d'intégrité et jusqu'à {credits} crédits. "
    "Sans majorité, aucune sanction. Les votes et leur décompte restent secrets.": (
        "The convicted person loses {integrity} integrity and up to {credits} credits. "
        "Without a majority, no penalty. Individual votes and the tally remain secret.",
        "يخسر الشخص المُدان {integrity} من السلامة وما يصل إلى {credits} قروش. "
        "بلا أغلبية، لا عقوبة. تبقى الأصوات وحصيلتها سرية.",
    ),
    "Le Tribunal. « Vos actes ont laissé des traces. »": (
        "The Tribunal. “Your actions have left traces.”",
        "المحكمة. «تركت أفعالكم آثارًا.»",
    ),
    "À l'étage 5, {name} a transmis à {victim} un faux code, refusé par la console.": (
        "On floor 5, {name} sent {victim} a false code, rejected by the console.",
        "في الطابق الخامس، [name:أرسل|أرسلت] {name} إلى {victim} رمزًا زائفًا رفضته وحدة التحكم.",
    ),
    "Présenter la preuve concernant {name}": (
        "Present the evidence concerning {name}",
        "عرض الدليل المتعلق بـ{name}",
    ),
    "Accuser {name} sur cette preuve publique": (
        "Accuse {name} using this public evidence",
        "اتهام {name} بهذا الدليل المعلن",
    ),
    "S'abstenir": ("Abstain", "الامتناع عن التصويت"),
    "Ne désigner personne. Votre vote reste secret.": (
        "Name no one. Your vote remains secret.",
        "عدم اتهام أحد. يبقى صوتك سريًا.",
    ),
    "Verdict : {name} est [name:condamné|condamnée].": (
        "Verdict: {name} is convicted.",
        "الحكم: {name} [name:مُدان|مُدانة].",
    ),
    "Aucun verdict. Personne n'est condamné.": (
        "No verdict. No one is convicted.",
        "لا حكم. لم تتم إدانة أحد.",
    ),
    "{name} quitte l'expérience : [name:il est éliminé|elle est éliminée].": (
        "{name} leaves the experiment: [name:he is eliminated|she is eliminated].",
        "[name:يغادر|تغادر] {name} التجربة: [name:تم إقصاؤه|تم إقصاؤها].",
    ),
    "Le scrutin est clos. La sortie est ouverte.": (
        "The ballot is closed. The exit is open.",
        "أُغلق الاقتراع. المخرج مفتوح.",
    ),
}
