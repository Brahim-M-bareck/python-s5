"""Traductions de l'étage 6 (`floor_06/narrative.py`), dans le même ordre."""

from ..common.translate import Translations

TEXTS: Translations = {
    # 1. règles affichées
    "Il y a une protection de moins que de survivants. Chacun peut en attribuer une, à soi ou à "
    "un autre, sans retour. À {price} crédits, le fonds commun paie une unité de plus.": (
        "There is one protection fewer than survivors. Each person may assign one, to themselves "
        "or to someone else, with no going back. At {price} credits, the shared fund pays for "
        "one more unit.",
        "عدد الحمايات أقل من عدد الناجين بواحدة. يستطيع كل شخص أن يمنح حماية واحدة، لنفسه أو "
        "لغيره، بلا رجعة. عند {price} قروش، يدفع الصندوق المشترك ثمن وحدة إضافية.",
    ),
    "Vous êtes [you:seul|seule] : aucune protection gratuite. Le fonds ({price} crédits) ou un "
    "jeton de protection peuvent encore vous couvrir.": (
        "You are alone: no free protection. The fund ({price} credits) or a protection token "
        "can still cover you.",
        "[you:أنت وحدك|أنتِ وحدكِ]: لا حماية مجانية. ما زال الصندوق ({price} قروش) أو رمز "
        "حماية [you:يستطيع أن يحميك|يستطيع أن يحميكِ].",
    ),
    "Après {turns} tours, chaque survivant sans protection perd {loss} d'intégrité.": (
        "After {turns} turns, every survivor without protection loses {loss} integrity.",
        "بعد {turns} أدوار، يخسر كل ناجٍ بلا حماية {loss} من السلامة.",
    ),
    # 2. textes des actions
    # « Attendre » et son aide sont déjà dans floor_05.py.
    "Prendre une protection pour vous": (
        "Take a protection for yourself",
        "[you:خذ|خذي] حماية [you:لنفسك|لنفسكِ]",
    ),
    "Une seule attribution par personne, et sans retour.": (
        "One assignment per person, with no going back.",
        "منحٌ واحد لكل شخص، بلا رجعة.",
    ),
    "Attribuer une protection à {name}": ("Give a protection to {name}", "منح حماية لـ{name}"),
    "Votre seule attribution, et sans retour.": (
        "Your only assignment, with no going back.",
        "منحك الوحيد، بلا رجعة.",
    ),
    "Céder votre protection à {name}": (
        "Hand your protection to {name}",
        "التنازل عن حمايتك لـ{name}",
    ),
    "Vous redevenez [you:exposé|exposée] à la pénalité.": (
        "You become exposed to the penalty again.",
        "[you:تعود معرّضًا|تعودين معرّضةً] للعقوبة.",
    ),
    "Utiliser un jeton de protection sur vous": (
        "Use a protection token on yourself",
        "[you:استخدم|استخدمي] رمز حماية [you:لنفسك|لنفسكِ]",
    ),
    "Utiliser un jeton de protection sur {name}": (
        "Use a protection token on {name}",
        "استخدام رمز حماية لـ{name}",
    ),
    "Jetons restants : {count}.": ("Tokens left: {count}.", "الرموز المتبقية: {count}."),
    "Verser {amount} [amount=1:crédit|crédits] au fonds": (
        "Pay {amount} [amount=1:credit|credits] into the fund",
        "دفع {amount} [amount=1:قرش|قروش] إلى الصندوق",
    ),
    "Fonds : {fund} sur {price}. Un versement qui dépasserait le prix est refusé.": (
        "Fund: {fund} of {price}. A payment that would go over the price is refused.",
        "الصندوق: {fund} من {price}. يُرفض كل دفع يتجاوز الثمن.",
    ),
    # 3. événements
    "{name} verse {amount} [amount=1:crédit|crédits] au fonds commun.": (
        "{name} pays {amount} [amount=1:credit|credits] into the shared fund.",
        "[name:يدفع|تدفع] {name} {amount} [amount=1:قرشًا|قروش] إلى الصندوق المشترك.",
    ),
    "Versement refusé : l'unité de plus est déjà payée.": (
        "Payment refused: the extra unit is already paid for.",
        "رُفض الدفع: الوحدة الإضافية مدفوعة بالفعل.",
    ),
    "Versement refusé : le fonds dépasserait le prix de l'unité.": (
        "Payment refused: the fund would go over the price of the unit.",
        "رُفض الدفع: كان الصندوق سيتجاوز ثمن الوحدة.",
    ),
    "Le fonds est plein : une unité de protection de plus sort du distributeur.": (
        "The fund is full: one more protection unit comes out of the dispenser.",
        "امتلأ الصندوق: تخرج وحدة حماية إضافية من الموزّع.",
    ),
    "{name} prend une protection pour [name:lui|elle].": (
        "{name} takes a protection for [name:himself|herself].",
        "[name:يأخذ|تأخذ] {name} حماية [name:لنفسه|لنفسها].",
    ),
    "{name} attribue une protection à {other}.": (
        "{name} gives a protection to {other}.",
        "[name:يمنح|تمنح] {name} حماية لـ{other}.",
    ),
    "{name} cède sa protection à {other}.": (
        "{name} hands their own protection to {other}.",
        "[name:يتنازل|تتنازل] {name} عن [name:حمايته|حمايتها] لـ{other}.",
    ),
    "{name} utilise un jeton de protection sur {other}.": (
        "{name} uses a protection token on {other}.",
        "[name:يستخدم|تستخدم] {name} رمز حماية لـ{other}.",
    ),
    "{name} utilise un jeton de protection sur [name:lui|elle]-même.": (
        "{name} uses a protection token on [name:himself|herself].",
        "[name:يستخدم|تستخدم] {name} رمز حماية [name:لنفسه|لنفسها].",
    ),
    "Trop tard : plus de protection possible pour {name} à ce moment du tour.": (
        "Too late: no protection possible for {name} at this point of the turn.",
        "فات الأوان: لم تعد حماية {name} ممكنة في هذه اللحظة من الدور.",
    ),
    "Chaque survivant porte une protection. Le sas s'ouvre.": (
        "Every survivor wears a protection. The airlock opens.",
        "كل ناجٍ يحمل حماية. تنفتح البوابة.",
    ),
    "Le temps est écoulé. La pénalité frappe ceux qui n'ont rien.": (
        "Time is up. The penalty strikes those who have nothing.",
        "انتهى الوقت. تضرب العقوبة من لا حماية لهم.",
    ),
    "{name} s'effondre : [name:il|elle] ne se relèvera pas.": (
        "{name} collapses: [name:he|she] will not get up.",
        "[name:ينهار|تنهار] {name}: [name:لن ينهض|لن تنهض] بعد الآن.",
    ),
    # 4. ouverture et bilan
    "Un vestiaire, un distributeur, un sas. « Il manque une protection. Laquelle ? »": (
        "A locker room, a dispenser, an airlock. “One protection is missing. Whose?”",
        "خزائن، وموزّع، وبوابة. «تنقص حماية واحدة. حماية مَن؟»",
    ),
    "Le distributeur contient {count} [count=1:protection|protections] pour {people} survivants.": (
        "The dispenser holds {count} [count=1:protection|protections] for {people} survivors.",
        "في الموزّع {count} [count=1:حماية|حمايات] لـ{people} ناجين.",
    ),
    "Le distributeur est vide. Vous êtes [you:seul|seule] face au sas.": (
        "The dispenser is empty. You stand alone before the airlock.",
        "الموزّع فارغ. [you:أنت وحدك|أنتِ وحدكِ] أمام البوابة.",
    ),
    "Réussite : tout le monde est protégé.": (
        "Success: everyone is protected.",
        "نجاح: الجميع محميّون.",
    ),
    "Échec : la pénalité, puis la sortie de secours.": (
        "Failure: the penalty, then the emergency exit.",
        "فشل: العقوبة، ثم مخرج الطوارئ.",
    ),
    "Le sas s'est ouvert au tour {turn}.": (
        "The airlock opened on turn {turn}.",
        "انفتحت البوابة في الدور {turn}.",
    ),
    "Votre protection vient de {name}.": (
        "Your protection came from {name}.",
        "جاءت حمايتك من {name}.",
    ),
    "Vous vous êtes [you:protégé|protégée].": (
        "You protected yourself.",
        "[you:حميت نفسك|حميتِ نفسكِ].",
    ),
    "Vous n'aviez pas de protection à la clôture.": (
        "You had no protection when time ran out.",
        "لم تكن لديك حماية عند الإغلاق.",
    ),
    "Le fonds commun a payé une unité de plus.": (
        "The shared fund paid for one more unit.",
        "دفع الصندوق المشترك ثمن وحدة إضافية.",
    ),
    "{name} n'a pas survécu à la pénalité.": (
        "{name} did not survive the penalty.",
        "[name:لم ينجُ|لم تنجُ] {name} من العقوبة.",
    ),
}
