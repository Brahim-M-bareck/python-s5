"""Traductions de l'étage 3 : indices du code et échanges d'indices (`floor_03/`)."""

from ..common.translate import Translations

TEXTS: Translations = {
    # ------------------------------------------------------------ 1. indices (rules.py)
    "Deux des quatre symboles de la solution sont identiques.": (
        "Two of the four symbols in the solution are identical.",
        "رمزان من الرموز الأربعة متطابقان في الحل الصحيح.",
    ),
    "La première position de la séquence est (☥).": (
        "The first position in the sequence is (☥).",
        "الموضع الأول في الترتيب هو (☥).",
    ),
    "La deuxième position est identique à la première (une paire).": (
        "The second position is identical to the first (a pair).",
        "الموضع الثاني يطابق الموضع الأول تماماً (زوج متطابق).",
    ),
    "La quatrième position de la séquence est (◆).": (
        "The fourth position in the sequence is (◆).",
        "الموضع الرابع في الترتيب هو المعيّن (◆).",
    ),
    "Je crois que la troisième position est (☢). Essaie-la en premier.": (
        "I think the third position is (☢). Try it first.",
        "أعتقد أن الموضع الثالث هو الإشعاع (☢). [you:جرّبه|جرّبيه] قبل غيره.",
    ),
    "La troisième position de la séquence est (★).": (
        "The third position in the sequence is (★).",
        "الموضع الثالث في الترتيب هو النجمة (★).",
    ),
    "{name} : {clue}": ("{name}: {clue}", "{name}: {clue}"),
    # ------------------------------------------------------------ 2. échanges (dialogue.py)
    "Tu m'as déjà donné cet indice. Si tu veux quelque chose en échange, demande-le.": (
        "You already gave me this clue. If you want something in return, ask for it.",
        "سبق أن [you:شاركتني|شاركتِني] هذا التلميح. إن كنت [you:تريد|تريدين] شيئاً مقابله، "
        "[you:اطلبه|اطلبيه] مباشرة.",
    ),
    "Bien joué, {name} : la preuve d'abord. C'est ce que j'attendais. "
    "Tu peux maintenant me demander mon indice.": (
        "Well played, {name}: proof first. That is what I was waiting for. "
        "You can now ask me for my clue.",
        "[name:أحسنتَ|أحسنتِ] يا {name}: الدليل أولاً. هذا ما كنت أنتظره. "
        "[name:يمكنك|يمكنكِ] الآن أن [name:تطلب|تطلبي] تلميحي.",
    ),
    "Merci de ta confiance, {name} ! J'en tiendrai compte quand on échangera nos indices.": (
        "Thank you for your trust, {name}! I will remember it when we trade clues.",
        "شكراً على ثقتك يا {name}! سأتذكر ذلك عندما نتبادل التلميحات.",
    ),
    "Information intéressante, {name}. Je ne promets rien encore, mais tu as mon attention.": (
        "Interesting information, {name}. I promise nothing yet, but you have my attention.",
        "معلومة مثيرة يا {name}. لا أعدك بشيء بعد، لكنك [name:لفتَّ|لفتِّ] انتباهي.",
    ),
    "Je t'ai déjà donné mon indice : « {clue} »": (
        "I already gave you my clue: “{clue}”",
        "سبق أن أعطيتك معلومتي: «{clue}»",
    ),
    "Tu as prouvé ta bonne foi, alors voici exactement ce que je sais : {clue}": (
        "You proved your good faith, so here is exactly what I know: {clue}",
        "[you:أثبتَّ|أثبتِّ] حسن نيتك، فإليك ما أعرفه بالضبط: {clue}",
    ),
    "Puisque nous jouons franc jeu, voici mon indice : {clue}": (
        "Since we are playing fair, here is my clue: {clue}",
        "بما أننا نلعب بنزاهة، إليك تلميحي: {clue}",
    ),
    "Prends cette information, et sers-t'en avec prudence : {clue}": (
        "Take this information, and use it carefully: {clue}",
        "[you:خذ|خذي] هذه المعلومة، [you:واستعملها|واستعمليها] بحذر: {clue}",
    ),
    "Pas d'indice sans contrepartie ni preuve. Donne d'abord le tien, ou prouve ton engagement.": (
        "No clue without something in return or proof. Give yours first, or prove your "
        "commitment.",
        "لا تلميح بلا مقابل أو دليل. [you:أعطني|أعطيني] تلميحك أولاً، أو [you:أثبت|أثبتي] التزامك.",
    ),
    "Je ne peux pas prendre ce risque maintenant. Montre une vraie coopération et je "
    "partagerai ce que je sais.": (
        "I cannot take that risk now. Show real cooperation and I will share what I know.",
        "لا أستطيع المخاطرة الآن. [you:أظهر|أظهري] تعاوناً حقيقياً وسأشارك ما أعرفه.",
    ),
    "Mes informations ne sont pas gratuites, {name}. Prouve-moi d'abord pourquoi je devrais "
    "t'aider.": (
        "My information is not free, {name}. First prove to me why I should help you.",
        "معلوماتي ليست مجانية يا {name}. [name:أثبت|أثبتي] لي أولاً لماذا عليّ مساعدتك.",
    ),
}
