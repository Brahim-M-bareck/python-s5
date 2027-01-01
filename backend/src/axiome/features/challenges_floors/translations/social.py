"""Traductions des négociations des étages sociaux 3-4 (`session/social_service.talk`)."""

from ..common.translate import Translations

TEXTS: Translations = {
    "Comme tu veux, {name}. Je me souviendrai de ce refus dans mes prochaines décisions.": (
        "As you wish, {name}. I will remember this refusal in my next decisions.",
        "كما [name:تشاء|تشائين] يا {name}. سأتذكر هذا الرفض في قراراتي القادمة.",
    ),
    "Marché conclu, {name}. J'ai noté ta promesse pour le prochain tour, et je surveillerai "
    "ton engagement.": (
        "Deal, {name}. I have noted your promise for the next turn, and I will watch your "
        "commitment.",
        "اتفقنا يا {name}. سجّلت وعدك للدور القادم، وسأراقب التزامك.",
    ),
    "Marché conclu, {name}. Ton engagement de dépôt compte pour ce tour, et j'agirai selon ton "
    "geste.": (
        "Deal, {name}. Your deposit pledge counts for this turn, and I will act on what you do.",
        "اتفقنا يا {name}. التزامك بالإيداع محسوب لهذا الدور، وسأتصرف وفق ما [name:تفعله|تفعلينه].",
    ),
    "Éloigne-toi, {name}. Je ne coopérerai pas avec toi et je ne te promets rien.": (
        "Stay away, {name}. I will not cooperate with you and I promise you nothing.",
        "[name:ابتعد|ابتعدي] يا {name}. لن أتعاون معك ولا أعدك بشيء.",
    ),
    "Je t'ai proposé de coopérer et tu n'as pas encore répondu, {name}. Que décides-tu ?": (
        "I offered to cooperate and you have not answered yet, {name}. What do you decide?",
        "عرضت عليك التعاون ولم [name:تُجب|تُجيبي] بعد يا {name}. ماذا [name:تقرر|تقررين]؟",
    ),
    "Rappelle-toi : nous avons un accord, et ta promesse tient toujours. Respecte-la à ce "
    "tour.": (
        "Remember: we have a deal, and your promise still stands. Keep it this turn.",
        "[you:تذكّر|تذكّري]: بيننا اتفاق، ووعدك ما زال قائماً. [you:احترمه|احترميه] في هذا الدور.",
    ),
    "Tu as refusé mon offre tout à l'heure, {name}, et je ne la répéterai pas. J'ai {credits} "
    "CR et {cells} cellules d'énergie, et j'agis en conséquence.": (
        "You refused my offer earlier, {name}, and I will not repeat it. I have {credits} CR "
        "and {cells} energy cells, and I act accordingly.",
        "[name:رفضتَ|رفضتِ] عرضي قبل قليل يا {name}، ولن أكرره. لديّ {credits} CR و{cells} "
        "خلايا طاقة، وأتصرف على هذا الأساس.",
    ),
    "J'ai {credits} CR et des informations qui peuvent changer l'issue. Coopères-tu avec moi "
    "au prochain tour ?": (
        "I have {credits} CR and information that can change the outcome. Will you cooperate "
        "with me next turn?",
        "لديّ {credits} CR ومعلومات قد تغيّر النتيجة. هل [you:تتعاون|تتعاونين] معي في الدور "
        "القادم؟",
    ),
    "Coopérer pourrait nous servir à ce stade. Es-tu d'accord pour coopérer au prochain "
    "tour ?": (
        "Cooperating could help us at this point. Do you agree to cooperate next turn?",
        "قد يفيدنا التعاون في هذه المرحلة. هل [you:توافق|توافقين] على التعاون في الدور القادم؟",
    ),
    "Je garde ma priorité pour moi, et j'ai {credits} CR. T'engages-tu à coopérer au "
    "prochain tour, comme preuve ?": (
        "I keep my priority for myself, and I have {credits} CR. Do you commit to cooperating "
        "next turn, as proof?",
        "أحتفظ بأولويتي لنفسي، ولديّ {credits} CR. هل [you:تلتزم|تلتزمين] بالتعاون في الدور "
        "القادم كدليل؟",
    ),
    "Es-tu d'accord pour coopérer au prochain tour ?": (
        "Do you agree to cooperate next turn?",
        "هل [you:توافق|توافقين] على التعاون في الدور القادم؟",
    ),
    "J'ai {credits} CR et {cells} cellules d'énergie. T'engages-tu à déposer une cellule "
    "dans le réacteur dans les deux prochains tours ?": (
        "I have {credits} CR and {cells} energy cells. Do you commit to depositing a cell in "
        "the reactor within the next two turns?",
        "لديّ {credits} CR و{cells} خلايا طاقة. هل [you:تلتزم|تلتزمين] بإيداع خلية في المفاعل "
        "خلال الدورين القادمين؟",
    ),
    "Tu as déjà trahi ta promesse envers moi : je ne te ferai pas confiance facilement. "
    "{offer}": (
        "You already broke your promise to me: I will not trust you easily. {offer}",
        "سبق أن [you:خنتَ|خنتِ] وعدك لي: لن أثق بك بسهولة. {offer}",
    ),
    "Tu as refusé avant, {name}, mais la situation a changé. {offer}": (
        "You refused before, {name}, but the situation has changed. {offer}",
        "[name:رفضتَ|رفضتِ] من قبل يا {name}، لكن الوضع تغيّر. {offer}",
    ),
    "Tu as respecté notre accord la dernière fois. {offer}": (
        "You kept our deal last time. {offer}",
        "[you:احترمتَ|احترمتِ] اتفاقنا في المرة الماضية. {offer}",
    ),
}
