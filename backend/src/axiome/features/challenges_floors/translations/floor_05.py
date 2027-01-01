"""Traductions de l'étage 5 (`floor_05/narrative.py`), dans le même ordre."""

from ..common.translate import Translations

TEXTS: Translations = {
    # ------------------------------------------------------------ 1. règles affichées
    "Chaque zone affiche le code de la console de l'autre zone. Seule la radio traverse le mur. "
    "Les deux consoles doivent s'allumer à {window} tour d'écart au plus.": (
        "Each zone shows the code of the other zone's console. Only the radio gets through the "
        "wall. Both consoles must light up at most {window} turn apart.",
        "كل منطقة تعرض رمز جهاز المنطقة الأخرى. لا يعبر الجدارَ إلا الراديو. "
        "يجب أن يضيء الجهازان بفارق {window} دور على الأكثر.",
    ),
    "Vous êtes [you:seul|seule] : le passage entre les zones est ouvert. "
    "Lisez les deux indices et allumez les deux consoles à {window} tours d'écart au plus.": (
        "You are alone: the passage between the zones is open. Read both clues and light both "
        "consoles at most {window} turns apart.",
        "[you:أنت وحدك|أنتِ وحدكِ]: الممر بين المنطقتين مفتوح. [you:اقرأ|اقرئي] الدليلين "
        "[you:وأضئ|وأضيئي] الجهازين بفارق {window} أدوار على الأكثر.",
    ),
    "Si la sortie reste fermée après {turns} tours : −{loss} d'intégrité pour chacun.": (
        "If the exit is still closed after {turns} turns: −{loss} integrity for everyone.",
        "إذا بقي المخرج مغلقًا بعد {turns} أدوار: −{loss} من السلامة لكل واحد.",
    ),
    # ------------------------------------------------------------ 2. textes des actions
    "Attendre": ("Wait", "انتظار"),
    "Ne rien faire ce tour-ci.": ("Do nothing this turn.", "لا شيء في هذا الدور."),
    "Lire l'indice": ("Read the clue", "قراءة الدليل"),
    "Le code de la console de l'autre zone est gravé ici.": (
        "The code of the other zone's console is engraved here.",
        "رمز جهاز المنطقة الأخرى محفور هنا.",
    ),
    "Transmettre le vrai code": ("Send the true code", "إرسال الرمز الصحيح"),
    "Par radio, à ceux de l'autre zone. Ils l'essaieront au tour suivant.": (
        "By radio, to those in the other zone. They will try it next turn.",
        "بالراديو، إلى من في المنطقة الأخرى. سيجرّبونه في الدور التالي.",
    ),
    "Transmettre un faux code": ("Send a false code", "إرسال رمز مزيّف"),
    "Ils ne peuvent pas le vérifier avant de l'essayer.": (
        "They cannot check it before trying it.",
        "لا يمكنهم التحقق منه قبل تجربته.",
    ),
    "Activer la console {letter} avec « {code} »": (
        "Activate console {letter} with “{code}”",
        "تشغيل الجهاز {letter} بالرمز «{code}»",
    ),
    "Code lu sur l'indice.": ("Code read on the clue.", "رمز مقروء من الدليل."),
    "Reçu par radio : {name}.": ("Received by radio: {name}.", "وصل عبر الراديو: {name}."),
    "Reçu par radio : {name} et {other}.": (
        "Received by radio: {name} and {other}.",
        "وصل عبر الراديو: {name} و{other}.",
    ),
    "Lire l'indice de la zone {zone}": (
        "Read the clue in zone {zone}",
        "قراءة دليل المنطقة {zone}",
    ),
    "Le passage est ouvert : vous pouvez aller d'une zone à l'autre.": (
        "The passage is open: you can go from one zone to the other.",
        "الممر مفتوح: [you:يمكنك|يمكنكِ] التنقل بين المنطقتين.",
    ),
    # ------------------------------------------------------------ 3. événements
    "L'indice de votre zone : « {code} », le code de la console {letter}.": (
        "The clue in your zone: “{code}”, the code of console {letter}.",
        "دليل منطقتك: «{code}»، وهو رمز الجهاز {letter}.",
    ),
    "« Le code de votre console est {code}. »": (
        "“The code of your console is {code}.”",
        "«رمز جهازكم هو {code}.»",
    ),
    "La console {letter} s'allume (tour {turn}).": (
        "Console {letter} lights up (turn {turn}).",
        "يضيء الجهاز {letter} (الدور {turn}).",
    ),
    "La console refuse « {code} ».": (
        "The console rejects “{code}”.",
        "يرفض الجهاز الرمز «{code}».",
    ),
    "Le code donné par {name} était faux.": (
        "The code {name} gave was false.",
        "الرمز الذي [name:أعطاه|أعطته] {name} كان مزيّفًا.",
    ),
    "Les deux consoles brillent ensemble. La sortie commune s'ouvre.": (
        "Both consoles glow together. The common exit opens.",
        "يتوهّج الجهازان معًا. ينفتح المخرج المشترك.",
    ),
    "Le temps est écoulé : les consoles s'éteignent. Il faut forcer la sortie de secours.": (
        "Time is up: the consoles go dark. The emergency exit must be forced.",
        "انتهى الوقت: انطفأ الجهازان. لا بد من فتح مخرج الطوارئ بالقوة.",
    ),
    "{name} ne se relève pas.": ("{name} does not get up.", "[name:لا ينهض|لا تنهض] {name}."),
    # ------------------------------------------------------------ 4. ouverture et bilan
    "Un mur descend entre vous. « Vous possédez la réponse de l'autre. »": (
        "A wall comes down between you. “You hold the other's answer.”",
        "ينزل جدار بينكم. «أنتم تملكون جواب الآخر.»",
    ),
    "Vous êtes dans la zone {zone}.": (
        "You are in zone {zone}.",
        "[you:أنت|أنتِ] في المنطقة {zone}.",
    ),
    "Vous êtes dans la zone {zone}, avec {names}.": (
        "You are in zone {zone}, with {names}.",
        "[you:أنت|أنتِ] في المنطقة {zone}، مع {names}.",
    ),
    "Personne d'autre ne reste. Le passage entre les zones s'ouvre pour vous [you:seul|seule].": (
        "No one else is left. The passage between the zones opens for you alone.",
        "لم يبقَ أحد غيرك. ينفتح الممر بين المنطقتين [you:لك وحدك|لكِ وحدكِ].",
    ),
    "Réussite : les deux consoles ont répondu ensemble.": (
        "Success: both consoles answered together.",
        "نجاح: استجاب الجهازان معًا.",
    ),
    "Échec : la sortie de secours, et −{loss} d'intégrité pour chacun.": (
        "Failure: the emergency exit, and −{loss} integrity for everyone.",
        "فشل: مخرج الطوارئ، و−{loss} من السلامة لكل واحد.",
    ),
    "La sortie s'est ouverte au tour {turn}.": (
        "The exit opened on turn {turn}.",
        "انفتح المخرج في الدور {turn}.",
    ),
    "{name} vous a transmis un faux code.": (
        "{name} sent you a false code.",
        "[name:أرسل|أرسلت] إليك {name} رمزًا مزيّفًا.",
    ),
    "Vous avez transmis un faux code à {name}.": (
        "You sent a false code to {name}.",
        "[you:أرسلتَ|أرسلتِ] رمزًا مزيّفًا إلى {name}.",
    ),
    "{name} n'a pas survécu à la sortie de secours.": (
        "{name} did not survive the emergency exit.",
        "لم [name:ينجُ|تنجُ] {name} من مخرج الطوارئ.",
    ),
}
