"""Traductions communes : les personnages, leurs profils et les points."""

from ..common.translate import Translations

TEXTS: Translations = {
    # --- Prénoms et noms ---
    "Victor": ("Victor", "فيكتور"),
    "Lena": ("Lena", "لينا"),
    "Adrian": ("Adrian", "أدريان"),
    "Emma": ("Emma", "إيما"),
    "Victor Moreau": ("Victor Moreau", "فيكتور مورو"),
    "Lena Voss": ("Lena Voss", "لينا فوس"),
    "Adrian Keller": ("Adrian Keller", "أدريان كيلر"),
    "Emma Laurent": ("Emma Laurent", "إيما لوران"),
    # --- Profils de l'écran de choix ---
    "Le Manipulateur": ("The Manipulator", "المتلاعب"),
    "L'Analyste": ("The Analyst", "المحلِّلة"),
    "Le Solitaire": ("The Loner", "المنفرد"),
    "La Protectrice": ("The Protector", "الحامية"),
    "Calme, brillant. Il ne dit jamais tout ce qu'il sait.": (
        "Calm, brilliant. He never tells you everything he knows.",
        "هادئ ولامع. لا يقول أبدًا كل ما يعرفه.",
    ),
    "Précise, méfiante. Elle veut une preuve avant d'accorder sa confiance.": (
        "Precise, wary. She wants proof before she trusts anyone.",
        "دقيقة وحذرة. تريد دليلًا قبل أن تمنح ثقتها.",
    ),
    "Impulsif, meneur. Il déteste devoir quelque chose à quelqu'un.": (
        "Impulsive, a leader. He hates owing anyone anything.",
        "مندفع وقيادي. يكره أن يكون مدينًا لأحد.",
    ),
    "Discrète, attentive. Elle remarque ce que les autres ne voient pas.": (
        "Quiet, attentive. She notices what others miss.",
        "هادئة ومنتبهة. تلاحظ ما لا يراه الآخرون.",
    ),
    "Son pouvoir s'éveillera dans un prochain étage.": (
        "[you:His|Her] power will awaken on a later floor.",
        "ستستيقظ [you:قدرته|قدرتها] الخاصة في طابق قادم.",
    ),
    "Force : une fois, il brise son coffre sans demander d'aide.": (
        "Strength: once, he can break open his locker without asking for help.",
        "القوة: يكسر خزانته مرة واحدة من دون طلب المساعدة.",
    ),
    # --- Points ---
    "{count} point": ("{count} point", "[count=1:نقطة واحدة|{count} نقطة]"),
    "{count} points": ("{count} points", "[count=2:نقطتين|{count} نقاط]"),
}
