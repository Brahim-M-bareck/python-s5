"""EN/AR serveur uniquement, y compris tous les dossiers approuvés."""

from ..common.translate import Translations
from ..floor_08 import narrative as n
from ..floor_08.content import DOSSIERS

TEXTS: dict[str, tuple[str, str]] = {
    n.OPENING: (
        "The Truth. “The system was not measuring your speed, but your choices.”",
        "الحقيقة. «لم يكن النظام يقيس سرعتكم، بل اختياراتكم.»",
    ),
    n.RULE: (
        "Activate {count} distinct stations to open the exit. Dossiers remain private.",
        "تفعيل {count} محطات مختلفة يفتح المخرج. تبقى الدوسيهات خاصة.",
    ),
    n.STAKES: (
        "After {turns} turns without success, each survivor loses {loss} integrity.",
        "بعد {turns} أدوار دون نجاح، يخسر كل ناجٍ {loss} من السلامة.",
    ),
    n.PRIVACY: (
        "Reading publishes nothing. Granting access only allows reading. Only the owner may "
        "publish their dossier after reading it.",
        "القراءة لا تنشر شيئًا. منح الوصول يتيح القراءة فقط. لا ينشر الدوسيه إلا صاحبه بعد قراءته.",
    ),
    n.ACTIVATE: ("Activate {name}'s station", "تفعيل محطة {name}"),
    n.ACTIVATE_HINT: (
        "Make its narrative fragment public without opening its dossier.",
        "إعلان الجزء السردي للمحطة دون فتح دوسيهها.",
    ),
    n.READ: ("Read {name}'s dossier", "قراءة دوسيه {name}"),
    n.READ_HINT: (
        "Consult this dossier in your reading area without publishing it.",
        "الاطلاع على هذا الدوسيه في مساحة القراءة الخاصة بك دون نشره.",
    ),
    n.GRANT: ("Allow {name} to read your dossier", "السماح لـ{name} بقراءة دوسيهك"),
    n.GRANT_HINT: (
        "Direct, permanent access; no automatic reading or publication.",
        "وصول مباشر ودائم؛ لا قراءة أو نشر تلقائيًا.",
    ),
    n.PUBLISH: ("Publish your dossier", "نشر دوسيهك"),
    n.PUBLISH_HINT: (
        "Make only your own, already-read dossier public.",
        "إعلان دوسيهك وحده بعد قراءته.",
    ),
    n.READ_NOTICE: (
        "The dossier is available in your reading area.",
        "الدوسيه متاح في مساحة القراءة الخاصة بك.",
    ),
    n.GRANTED: (
        "{name} allows {other} to read their dossier.",
        "[name:يسمح|تسمح] {name} لـ{other} بقراءة [name:دوسيهه|دوسيهها].",
    ),
    n.PUBLISHED: (
        "{name} publishes their dossier.", "[name:ينشر|تنشر] {name} [name:دوسيهه|دوسيهها].",
    ),
    n.TIMEOUT: (
        "Time is up: each survivor loses {loss} integrity.",
        "انتهى الوقت: يخسر كل ناجٍ {loss} من السلامة.",
    ),
    n.SUCCESS: (
        "The stations have revealed their fragments. The exit is open.",
        "كشفت المحطات أجزاءها السردية. المخرج مفتوح.",
    ),
    n.RESCUE: (
        "After the penalty, the emergency exit is open to survivors.",
        "بعد العقوبة، ينفتح مخرج الطوارئ للناجين.",
    ),
    "But : prédire les choix sociaux.": (
        "Purpose: predict social choices.", "الهدف: التنبؤ بالاختيارات الاجتماعية.",
    ),
    "Les promesses sont journalisées.": ("Promises are logged.", "يسجّل النظام الوعود."),
    "Consentement initial limité.": ("Limited initial consent.", "كانت الموافقة الأولية محدودة."),
    "Le système compare comportements et principes.": (
        "The system compares behaviour and principles.", "يقارن النظام السلوك بالمبادئ.",
    ),
}

# Même ordre que content.DOSSIERS ; zip(strict=True) refuse une traduction manquante.
DOSSIER_TRANSLATIONS = (
    (
        ("The limits of prediction", "حدود التنبؤ"),
        (
            "Recorded consent: Victor agreed to take part in a study of cooperation decisions, "
            "based on his former experience as an analyst. The description provided concerned "
            "comparing participants' plans and their outcomes within a limited simulation.",
            "الموافقة المسجّلة: وافق Victor على المشاركة في دراسة لقرارات التعاون، مستندة إلى "
            "خبرته السابقة في التحليل. كان الوصف المقدّم يتناول مقارنة خطط المشاركين ونتائجها "
            "داخل محاكاة محدودة.",
        ),
        (
            "What the dossier reveals: the Axiome Foundation extended observation to how the "
            "participant reassesses others when his information is incomplete and their "
            "promises uncertain. This extension was not covered by the recorded consent.",
            "ما تكشفه الوثيقة: وسّعت Fondation Axiome الرصد ليشمل الطريقة التي يعيد بها المشارك "
            "تقدير الآخرين عندما تصبح معلوماته ناقصة ووعودهم غير مضمونة. لم يكن هذا التوسّع "
            "مشمولًا بالموافقة المسجّلة.",
        ),
        (
            "Conclusion: the study did not only measure the accuracy of his plan; it examined "
            "what happens to his trust when the plan can no longer explain other people.",
            "الخلاصة: لم تكن الدراسة تقيس دقة خطته وحدها؛ كانت تدرس ما يحدث لثقته حين تعجز "
            "الخطة عن تفسير الآخرين.",
        ),
    ),
    (
        ("The limits of autonomy", "حدود الاستقلال"),
        (
            "Recorded consent: Lena agreed to a technical assessment involving problem-solving "
            "and exchanging information when needed. Her consent did not include using her "
            "past experience of betrayal to design test situations.",
            "الموافقة المسجّلة: وافقت Lena على تقييم تقني يتضمن حل مشكلات وتبادل معلومات عند "
            "الحاجة. لم تتضمن موافقتها استخدام تجربتها السابقة مع الخيانة لصياغة مواقف الاختبار.",
        ),
        (
            "What the dossier reveals: the Axiome Foundation included that experience among "
            "the reasons for selecting her and linked the study of her autonomy to situations "
            "where others' information becomes necessary. It also recorded exchanged promises "
            "to compare them with later actions, beyond the scope presented to her.",
            "ما تكشفه الوثيقة: أدرجت Fondation Axiome تلك التجربة ضمن مبررات اختيارها، وربطت "
            "دراسة استقلالها بمواقف تصبح فيها معلومات الآخرين ضرورية. كما سجّلت الوعود "
            "المتبادلة لمقارنتها بالأفعال اللاحقة، خارج النطاق الذي عُرض عليها.",
        ),
        (
            "Conclusion: the question was not only whether she could act alone, but when she "
            "would accept depending on someone else and what would make her step back.",
            "الخلاصة: لم يكن السؤال فقط هل تستطيع العمل وحدها، بل متى تقبل الاعتماد على "
            "شخص آخر، وما الذي يجعلها تتراجع.",
        ),
    ),
    (
        ("The limits of influence", "حدود التأثير"),
        (
            "Recorded consent: Adrian agreed to a negotiation simulation studying ways of "
            "presenting information and building agreements. His consent concerned that "
            "specific simulation.",
            "الموافقة المسجّلة: وافق Adrian على المشاركة في محاكاة تفاوض تُدرس فيها أساليب "
            "عرض المعلومات وبناء الاتفاقات. كانت الموافقة تخص تلك المحاكاة المحددة.",
        ),
        (
            "What the dossier reveals: the Axiome Foundation extended the analysis to the "
            "effects of negotiation on relationships between participants and the gap between "
            "what is said and what the other person understands. The recorded consent does "
            "not authorize this broader use.",
            "ما تكشفه الوثيقة: وسّعت Fondation Axiome التحليل إلى أثر التفاوض في العلاقات بين "
            "المشاركين، وإلى الفرق بين ما يقال وما يفهمه الطرف الآخر. لا تتضمن الموافقة "
            "المسجّلة إذنًا بهذا الاستخدام الأوسع.",
        ),
        (
            "Conclusion: the Foundation's interest in influence does not prove that Adrian "
            "deceived anyone. This dossier documents an overreach of consent, not a "
            "conviction of its owner.",
            "الخلاصة: اهتمام المؤسسة بالتأثير لا يثبت أن Adrian خدع أحدًا. هذا الدوسيه يوثّق "
            "تجاوز نطاق الموافقة، لا إدانة صاحبه.",
        ),
    ),
    (
        ("The limits of care", "حدود الرعاية"),
        (
            "Recorded consent: Emma agreed to a study of cooperation and responses to requests "
            "for help, based on her medical experience. Her consent did not include using her "
            "sense of responsibility toward others as a means of pressure.",
            "الموافقة المسجّلة: وافقت Emma على دراسة تتناول التعاون والاستجابة لطلبات المساعدة، "
            "بالاستناد إلى خبرتها الطبية. لم تتضمن موافقتها استخدام إحساسها بالمسؤولية تجاه "
            "الآخرين وسيلةً للضغط عليها.",
        ),
        (
            "What the dossier reveals: the Axiome Foundation included situations where "
            "self-protection conflicts with helping others among its tools for comparing "
            "principles and behaviour. This kind of pressure was not explained in the "
            "recorded consent.",
            "ما تكشفه الوثيقة: أدرجت Fondation Axiome مواقف تتعارض فيها حماية الذات مع مساعدة "
            "الآخرين ضمن أدوات المقارنة بين المبادئ والسلوك. لم يكن هذا النوع من الضغط "
            "موضحًا في الموافقة المسجّلة.",
        ),
        (
            "Conclusion: the Foundation was not only observing help being given; it was also "
            "studying the cost the participant might accept to remain true to her principles.",
            "الخلاصة: لم تكن المؤسسة تراقب المساعدة وحدها؛ كانت تدرس أيضًا الكلفة التي قد "
            "تقبلها المشاركة كي تبقى وفية لمبادئها.",
        ),
    ),
)

for dossier, translations in zip(DOSSIERS, DOSSIER_TRANSLATIONS, strict=True):
    TEXTS.update(zip((dossier.title, *dossier.paragraphs), translations, strict=True))

# Les textes partagés (attente, élimination) sont déjà enregistrés dans F05/F07.
CATALOGUE: Translations = TEXTS
