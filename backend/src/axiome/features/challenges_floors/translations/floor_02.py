"""Traductions de l'étage 2 : l'écran, les répliques, puis les scènes.

« [doc:هذا|هذه] » s'accorde avec le document dont on parle : en arabe, la photographie, la
lettre et l'attestation de décès sont féminines. L'énigme des nombres (cinq ou quatre) doit
rester exacte dans toutes les langues.
"""

from ..common.translate import Translations

SCREEN: Translations = {  # floor_02/narrative.py et grammar.py
    "Vous dessinez une cinquième chaise sur le plan. Puis vous l'effacez.": (
        "You draw a fifth chair on the plan. Then you erase it.",
        "ترسم كرسيًا خامسًا على المخطط. ثم تمحوه.",
    ),
    "La case du témoin est vide. Vous signez seule.": (
        "The witness box is empty. You sign alone.",
        "خانة الشاهد فارغة. توقّعين وحدك.",
    ),
    "Cinq sont entrés. Vous en comptez quatre qui sortent.": (
        "Five went in. You count four coming out.",
        "دخل خمسة. وتعدّ أربعة يخرجون.",
    ),
    "Vous redressez le col de quelqu'un sans visage. « Souris, c'est pour nous. »": (
        "You straighten the collar of someone with no face. “Smile, it's for us.”",
        "تعدّلين ياقة شخص بلا وجه. «ابتسامة، إنها لنا».",
    ),
    "Vous avez trouvé un dossier scellé sur quelqu'un d'autre. Le lire donne un indice, "
    "mais brise le sceau. Le rendre scellé, ou le détruire, vous vaut la confiance de "
    "cette personne, et sa parole de vous épargner.": (
        "You have found a sealed file about someone else. Reading it gives a clue but breaks the "
        "seal. Returning it sealed, or destroying it, earns you that person's trust, and their "
        "word to spare you.",
        "عثرت على ملف مختوم عن شخص آخر. قراءته تعطي دليلًا لكنها تكسر الختم. أما إعادته "
        "مختومًا أو إتلافه فيكسبك ثقة ذلك الشخص، وكلمته بألا يصوّت ضدك.",
    ),
    "Faites archiver trois documents authentiques en {turns} tours.": (
        "Get three genuine documents archived within {turns} turns.",
        "المطلوب أرشفة ثلاث وثائق أصلية خلال {turns} أدوار.",
    ),
    "{goal} Un dépôt est archivé au tour suivant. Si un faux est archivé, ou si le "
    "temps s'écoule, vous perdez chacun {cost}.": (
        "{goal} A submitted document is archived on the next turn. If a forgery is archived, or "
        "if time runs out, you each lose {cost}.",
        "{goal} تُؤرشف الوثيقة في الدور التالي لتقديمها. وإن أُرشفت وثيقة مزوّرة أو نفد الوقت، "
        "يخسر كل منكما {cost}.",
    ),
    "{goal} L'un dépose, un autre signe à un tour suivant. Si un faux est archivé, ou si "
    "le temps s'écoule, l'un de vous descend.": (
        "{goal} One person submits, another signs on a later turn. If a forgery is archived, or "
        "if time runs out, one of you goes down.",
        "{goal} يقدّم أحدكم الوثيقة، ويوقّعها آخر في دور لاحق. وإن أُرشفت وثيقة مزوّرة أو نفد "
        "الوقت، يسقط واحد منكم.",
    ),
    "Choisissez qui descendra. Rompre votre parole coûte {cost}.": (
        "Choose who will go down. Breaking your word costs {cost}.",
        "عليك اختيار من سيسقط. الإخلال بكلمتك يكلّف {cost}.",
    ),
    # --- Titres et contenus ---
    "Registre d'entrée": ("Entry log", "سجل الدخول"),
    "Plan du bâtiment": ("Building plan", "مخطط المبنى"),
    "Rapport de disparition": ("Missing person report", "تقرير اختفاء"),
    "Photographie": ("Photograph", "صورة فوتوغرافية"),
    "Lettre de démission": ("Resignation letter", "رسالة استقالة"),
    "Acte de décès": ("Death certificate", "شهادة وفاة"),
    "{title} A": ("{title} A", "{title} (أ)"),
    "{title} B": ("{title} B", "{title} (ب)"),
    "Entrées : 5. Sorties : 4. Dernier badge : A. K.": (
        "Entries: 5. Exits: 4. Last badge: A. K.",
        "الداخلون: 5. الخارجون: 4. آخر شارة: أ. ك.",
    ),
    "Cinq postes de travail. Conception : V. M.": (
        "Five workstations. Designed by: V. M.",
        "خمسة مكاتب عمل. التصميم: ف. م.",
    ),
    "Équipe de cinq. Une ligne est barrée. Rédigé par L. V.": (
        "Team of five. One line is struck out. Written by L. V.",
        "فريق من خمسة. سطر مشطوب. التحرير: ل. ف.",
    ),
    "Cinq personnes. Un visage est arraché. La main d'Emma est posée sur son épaule.": (
        "Five people. One face has been torn off. Emma's hand rests on that person's shoulder.",
        "خمسة أشخاص. وجه أحدهم ممزّق. ويد إيما على كتفه.",
    ),
    "Entrées : 4. Sorties : 4. Dernier badge : A. K.": (
        "Entries: 4. Exits: 4. Last badge: A. K.",
        "الداخلون: 4. الخارجون: 4. آخر شارة: أ. ك.",
    ),
    "Quatre postes de travail. Conception : V. M.": (
        "Four workstations. Designed by: V. M.",
        "أربعة مكاتب عمل. التصميم: ف. م.",
    ),
    "Équipe de quatre. Une ligne est barrée. Rédigé par L. V.": (
        "Team of four. One line is struck out. Written by L. V.",
        "فريق من أربعة. سطر مشطوب. التحرير: ل. ف.",
    ),
    "« L'équipe de quatre continuera sans moi. » La signature est illisible.": (
        "“The team of four will carry on without me.” The signature is illegible.",
        "«سيواصل فريق الأربعة من دوني». والتوقيع غير مقروء.",
    ),
    "« Quatre témoins présents. » Le nom a été effacé.": (
        "“Four witnesses present.” The name has been erased.",
        "«حضر أربعة شهود». والاسم ممحوّ.",
    ),
    # --- Actions ---
    "Le vote est secret.": ("The vote is secret.", "التصويت سري."),
    "Vous avez donné votre parole : la rompre coûte {cost}, et tous le sauront.": (
        "You gave your word: breaking it costs {cost}, and everyone will know.",
        "أعطيت كلمتك: الإخلال بها يكلّف {cost}، وسيعلم الجميع.",
    ),
    "{hint} [name:Il|Elle] porte déjà {votes} voix.": (
        "{hint} [name:He|She] already has [votes=1:1 vote|{votes} votes].",
        "{hint} [name:عليه|عليها] من الآن [votes=1:صوت واحد|{votes} أصوات].",
    ),
    "Voter contre {name}": ("Vote against {name}", "التصويت ضد {name}"),
    "Scellé : sa confiance et sa parole. La preuve existe encore, chez {name}.": (
        "Sealed: earns trust and a promise. The evidence still exists, with {name}.",
        "مختومًا: تكسب الثقة والكلمة. ويبقى الدليل موجودًا، عند {name}.",
    ),
    "Le sceau est brisé : ni confiance, ni parole.": (
        "The seal is broken: no trust, no promise.",
        "الختم مكسور: لا ثقة ولا كلمة.",
    ),
    "Briser le sceau et lire": ("Break the seal and read", "كسر الختم والقراءة"),
    "Un indice sur un document du bureau. Le sceau ne se répare pas.": (
        "A clue about a document on the desk. The seal cannot be mended.",
        "دليل عن إحدى وثائق المكتب. والختم لا يُصلَح.",
    ),
    "Rendre le dossier à {name}": ("Return the file to {name}", "إعادة الملف إلى {name}"),
    "Broyer le dossier": ("Shred the file", "تمزيق الملف"),
    "Sa confiance et sa parole, même sans le sceau. La preuve sera perdue pour un "
    "étage futur, et tout le monde entendra la machine.": (
        "Earns trust and a promise, even without the seal. The evidence will be lost for a later "
        "floor, and everyone will hear the machine.",
        "تكسب الثقة والكلمة، حتى بلا ختم. لكن الدليل سيضيع قبل طابق قادم، والجميع سيسمعون الآلة.",
    ),
    "Garder le dossier": ("Keep the file", "الاحتفاظ بالملف"),
    "Une preuve contre {name} pour un étage futur. Sa confiance en vous baisse.": (
        "Evidence against {name} for a later floor. [name:His|Her] trust in you drops.",
        "دليل ضد {name} لطابق قادم. لكن [name:ثقته|ثقتها] بك تنخفض.",
    ),
    "Authentique et archivé{e} : {gain} point pour vous.": (
        "Genuine and archived: {gain} point for you.",
        "إن كانت الوثيقة أصلية وأُرشفت: {gain} لك.",
    ),
    "{Il} sera archivé{e}. Authentique : {reward} point pour vous.": (
        "It will be archived. If genuine: {reward} point for you.",
        "ستُؤرشف الوثيقة. إن كانت أصلية: {reward} لك.",
    ),
    "{Il} vous concerne. Authentique, ce sera un aveu : ni gain, ni perte.": (
        "It is about you. If genuine, this is a confession: no gain, no loss.",
        "هذه الوثيقة تخصّك. إن كانت أصلية فهذا اعتراف: لا ربح ولا خسارة.",
    ),
    "{Il} vous concerne. Authentique : {reward} pour la signature, {loss} pour le "
    "secret. Au total : {total}.": (
        "It is about you. If genuine: {reward} for signing, {loss} for the secret. Total: {total}.",
        "هذه الوثيقة تخصّك. إن كانت أصلية: {reward} للتوقيع، و{loss} للسر. المجموع: {total}.",
    ),
    "L'examiner": ("Examine it", "فحص الوثيقة"),
    "Vous [you:seul|seule] verrez ce qu'{il} contient.": (
        "Only you will see what it says.",
        "أنت وحدك [you:سترى|سترين] محتواها.",
    ),
    "{Le} déclarer authentique": ("Declare it genuine", "إعلان أنها أصلية"),
    "{Le} déclarer {faux}": ("Declare it a forgery", "إعلان أنها مزوّرة"),
    "Vous pouvez mentir. Si l'archiviste vous dément, on vous croira moins.": (
        "You can lie. If the archivist proves you wrong, people will believe you less.",
        "الكذب ممكن. لكن إن كذّبك أمين الأرشيف، ستقلّ ثقة الآخرين بكلامك.",
    ),
    "{Le} déposer": ("Submit it", "تقديم الوثيقة"),
    "{Le} signer": ("Sign it", "توقيع الوثيقة"),
    "{Le} retirer": ("Withdraw it", "سحب الوثيقة"),
    "Une seule fois. {Il} retourne sur le bureau.": (
        "Only once. It goes back on the desk.",
        "مرة واحدة فقط. وتعود الوثيقة إلى المكتب.",
    ),
    "Examiner": ("Examine", "فحص"),
    "Déclarer authentique": ("Declare genuine", "إعلان أنها أصلية"),
    "Déclarer {faux}": ("Declare a forgery", "إعلان أنها مزوّرة"),
    "Déposer": ("Submit", "تقديم"),
    "Signer": ("Sign", "توقيع"),
    "Retirer": ("Withdraw", "سحب"),
    "{verb} : {title}": ("{verb}: {title}", "{verb}: {title}"),
    # --- Actions perdues et points ---
    "{who} l'a déposé{e} en premier.": (
        "{who} submitted it first.",
        "[who:سبقك {who} وقدّمها|سبقتك {who} وقدّمتها].",
    ),
    "{who} l'a signé{e} en premier.": (
        "{who} signed it first.",
        "[who:سبقك {who} ووقّعها|سبقتك {who} ووقّعتها].",
    ),
    "{who} vient de {le} retirer.": (
        "{who} has just withdrawn it.",
        "[who:سحبها|سحبتها] {who} للتو.",
    ),
    "Un faux vient d'être archivé.": (
        "A forgery has just been archived.",
        "أُرشفت وثيقة مزوّرة للتو.",
    ),
    "Les trois places sont déjà prises.": (
        "All three places are already taken.",
        "امتلأت الأماكن الثلاثة.",
    ),
    "La dernière place vient d'être prise.": (
        "The last place has just been taken.",
        "أُخذ المكان الأخير للتو.",
    ),
    "vérité déposée": ("truth submitted", "تقديم حقيقة"),
    "vérité signée": ("truth signed", "توقيع حقيقة"),
    "secret révélé": ("secret revealed", "سرّ انكشف"),
    "parole rompue": ("broken word", "إخلال بالكلمة"),
    "échec partagé": ("shared failure", "فشل مشترك"),
    # --- Mots insérés dans les répliques ---
    "cette lettre": ("this letter", "هذه الرسالة"),
    "cet acte": ("this certificate", "هذه الشهادة"),
    "Démission": ("Resigned", "استقالة"),
    "Décès": ("Deceased", "وفاة"),
}

LINES: Translations = {  # floor_02/lines.py, même ordre
    # --- Souvenirs de l'étage 1 ---
    "Tu as passé la porte sans te retourner, {nom}. J'ai bonne mémoire.": (
        "You walked through that door without looking back, {nom}. I have a good memory.",
        "عبرت الباب ولم تلتفت خلفك، يا {nom}. وذاكرتي قوية.",
    ),
    "J'étais encore dehors, {nom}. Tu le savais.": (
        "I was still outside, {nom}. You knew that.",
        "كنت ما زلت في الخارج، يا {nom}. وكنت تعلم ذلك.",
    ),
    "Tu m'as laissé tenir cette porte, {nom}. Je n'oublie pas.": (
        "You left me holding that door, {nom}. I don't forget.",
        "تركتني أمسك ذلك الباب، يا {nom}. أنا لا أنسى.",
    ),
    "J'ai tenu la porte, {nom}. Tu n'as pas fait demi-tour.": (
        "I held the door, {nom}. You didn't turn back.",
        "أمسكت الباب، يا {nom}. ولم [nom:تعد|تعودي] أدراجك.",
    ),
    "La porte, tout à l'heure… Un simple calcul, {nom}.": (
        "The door, earlier… Simple arithmetic, {nom}.",
        "الباب، قبل قليل… مجرد حساب، يا {nom}.",
    ),
    "Je ne suis pas revenue, {nom}. Je n'ai pas d'excuse.": (
        "I didn't come back, {nom}. I have no excuse.",
        "لم أعد من أجلك، يا {nom}. لا عذر لي.",
    ),
    "Tu es là, non ? Alors n'en parlons plus.": (
        "You're here, aren't you? Then let's drop it.",
        "أنت هنا، أليس كذلك؟ إذن انتهى الموضوع.",
    ),
    "Je ne suis pas revenue te chercher… Pardon, {nom}.": (
        "I didn't come back for you… I'm sorry, {nom}.",
        "لم أعد إليك… سامحني، يا {nom}.",
    ),
    "Un faux code, {nom}. J'admire l'audace. Pas deux fois.": (
        "A false code, {nom}. I admire the nerve. Not twice.",
        "رمز كاذب، يا {nom}. تعجبني الجرأة. لكن ليس مرتين.",
    ),
    "Ton code était faux, {nom}. Ici, je vérifierai tout.": (
        "Your code was false, {nom}. In here, I'll check everything.",
        "كان رمزك كاذبًا، يا {nom}. هنا سأتحقق من كل شيء.",
    ),
    "Tu m'as menti sur mon code, {nom}. Ne recommence pas.": (
        "You lied to me about my code, {nom}. Don't do it again.",
        "كذبت عليّ بشأن رمزي، يا {nom}. لا [nom:تكرّرها|تكرّريها].",
    ),
    "Pourquoi m'avoir menti, {nom} ? Je t'aurais fait confiance.": (
        "Why did you lie to me, {nom}? I would have trusted you.",
        "لماذا كذبت عليّ، يا {nom}؟ كنت سأثق بك.",
    ),
    "Ce code, {nom}… Disons une erreur de lecture.": (
        "That code, {nom}… Let's call it a misreading.",
        "ذلك الرمز، يا {nom}… لنقل إنه خطأ في القراءة.",
    ),
    "Je t'ai menti sur ton code, {nom}. Je le regrette.": (
        "I lied to you about your code, {nom}. I regret it.",
        "كذبت عليك بشأن رمزك، يا {nom}. وأنا نادمة.",
    ),
    "Le code était faux. Voilà, c'est dit.": (
        "The code was false. There, I've said it.",
        "كان الرمز كاذبًا. ها قد قلتها.",
    ),
    "Pour le code… J'avais peur. Pardon, {nom}.": (
        "About the code… I was scared. I'm sorry, {nom}.",
        "بخصوص الرمز… كنت خائفة. أعتذر، يا {nom}.",
    ),
    "Quelqu'un devait revenir. Personne ne l'a fait.": (
        "Someone should have gone back. Nobody did.",
        "كان على أحدنا أن يعود. ولم يفعل أحد.",
    ),
    "Je n'ai pas fait demi-tour. Je ne cesse d'y penser.": (
        "I didn't turn back. I can't stop thinking about it.",
        "لم أرجع. ولا أكفّ عن التفكير في ذلك.",
    ),
    "J'ai continué. N'importe qui l'aurait fait.": (
        "I kept going. Anyone would have.",
        "تابعت طريقي. أي شخص كان سيفعل ذلك.",
    ),
    "{nom}… J'aurais dû revenir.": ("{nom}… I should have gone back.", "{nom}… كان عليّ أن أعود."),
    # --- Le dossier ---
    "Je le garde. Par prudence, bien sûr.": (
        "I'm keeping it. As a precaution, of course.",
        "سأحتفظ به. من باب الحيطة، طبعًا.",
    ),
    "Il sera plus en sécurité avec moi.": (
        "It'll be safer with me.",
        "سيكون معي في أمان أكبر.",
    ),
    "Je te le rendrai. Un jour, peut-être.": (
        "I'll give it back. One day, perhaps.",
        "سأعيده إليك. يومًا ما، ربما.",
    ),
    "Je le garde tant que je n'ai pas compris.": (
        "I'm keeping it until I understand.",
        "سأحتفظ به إلى أن أفهم.",
    ),
    "Pas avant d'avoir vérifié deux ou trois choses.": (
        "Not until I've checked a few things.",
        "ليس قبل أن أتحقق من بعض الأمور.",
    ),
    "Il reste avec moi. Discussion terminée.": (
        "It stays with me. End of discussion.",
        "سيبقى معي. انتهى النقاش.",
    ),
    "Je le garde. Ne me demande pas pourquoi.": (
        "I'm keeping it. Don't ask me why.",
        "سأحتفظ به. بلا أسئلة.",
    ),
    "Je préfère le garder. Je suis désolée.": (
        "I'd rather keep it. I'm sorry.",
        "أفضّل أن أحتفظ به. أنا آسفة.",
    ),
    "Je ne peux pas te le rendre… Pas encore.": (
        "I can't give it back to you… Not yet.",
        "لا أستطيع أن أعيده إليك… ليس بعد.",
    ),
    "Scellé. Je tenais à ce que tu le remarques.": (
        "Sealed. I did want you to notice.",
        "مختوم. أردت أن [you:تلاحظ|تلاحظي] ذلك.",
    ),
    "Intact. La curiosité est un vilain défaut, après tout.": (
        "Untouched. Curiosity killed the cat, after all.",
        "سليم. فالفضول عادة سيئة، في النهاية.",
    ),
    "Je ne l'ai pas ouvert. Vérifie le sceau.": (
        "I didn't open it. Check the seal.",
        "لم أفتحه. [you:تحقّق|تحقّقي] من الختم.",
    ),
    "Regarde la cire : elle est intacte.": (
        "Look at the wax: it's intact.",
        "[you:انظر|انظري] إلى الشمع: إنه سليم.",
    ),
    "Fermé, comme je l'ai trouvé.": ("Closed, just as I found it.", "مغلق، كما وجدته."),
    "Le sceau est intact. Regarde-le, si tu ne me crois pas.": (
        "The seal's intact. Look at it, if you don't believe me.",
        "الختم سليم. [you:انظر|انظري] إليه، إن كنت لا [you:تصدّقني|تصدّقينني].",
    ),
    "Personne ne l'a ouvert. Prends-le, on est quittes.": (
        "Nobody opened it. Take it, we're even.",
        "لم يفتحه أحد. [you:خذه|خذيه]، ولا دَين بيننا.",
    ),
    "Fermé. Tes histoires ne me regardent pas.": (
        "Closed. Your business is none of mine.",
        "مغلق. قصصك لا تعنيني.",
    ),
    "C'est à toi. Je n'ai rien lu.": (
        "This is yours. I didn't read any of it.",
        "هذا لك. لم أقرأ شيئًا.",
    ),
    "Il est encore fermé. Je n'ai pas regardé.": (
        "It's still closed. I didn't look.",
        "ما زال مغلقًا. لم أنظر فيه.",
    ),
    "Je ne l'ai pas ouvert. Je te le promets.": (
        "I didn't open it. I promise you.",
        "لم أفتحه. أعدك.",
    ),
    "Le sceau ? Il était déjà fragile.": (
        "The seal? It was already fragile.",
        "الختم؟ كان هشًّا من قبل.",
    ),
    "Je l'ai lu. Je préfère que tu le saches.": (
        "I read it. I'd rather you knew.",
        "قرأته. أفضّل أن [you:تعرف|تعرفي] ذلك.",
    ),
    "Je l'ai ouvert. Voilà. Reprends-le.": (
        "I opened it. There. Take it back.",
        "فتحته. هذا كل شيء. [you:استعده|استعيديه].",
    ),
    "Je l'ai ouvert… Pardon.": ("I opened it… I'm sorry.", "فتحته… أعتذر."),
    "Plus de papier, plus de problème.": ("No paper, no problem.", "لا ورق، لا مشكلة."),
    "Détruire une preuve… Je n'aime pas ça.": (
        "Destroying evidence… I don't like it.",
        "إتلاف دليل… لا يعجبني هذا.",
    ),
    "Personne ne lira ça. Jamais.": (
        "Nobody will read that. Ever.",
        "لن يقرأ أحد هذا. أبدًا.",
    ),
    "Voilà. C'est fini.": ("There. It's over.", "ها قد انتهى الأمر."),
    "Tu l'as lu ?": ("Did you read it?", "هل قرأته؟"),
    "Mon dossier. Tu l'as ouvert ?": ("My file. Did you open it?", "ملفي. هل فتحته؟"),
    "Le sceau. Tu y as touché ?": ("The seal. Did you touch it?", "الختم. هل لمسته؟"),
    "… D'habitude, je vérifie.": ("… Usually, I check.", "… عادةً أتحقّق."),
    "… Bien. Pour cette fois, je te crois.": (
        "… Fine. Just this once, I believe you.",
        "… حسنًا. هذه المرة، أصدّقك.",
    ),
    "… Merci. Je ne m'y attendais pas.": (
        "… Thank you. I wasn't expecting that.",
        "… شكرًا. لم أتوقع ذلك.",
    ),
    # --- Remarques sans document ---
    "Cinq chaises autour de ce bureau. Je ne sais pas pourquoi ça me gêne.": (
        "Five chairs around this desk. I don't know why that bothers me.",
        "خمسة كراسٍ حول هذا المكتب. لا أدري لماذا يزعجني ذلك.",
    ),
    "Cinq cercles de café sur le bois. J'ai compté deux fois.": (
        "Five coffee rings on the wood. I counted twice.",
        "خمس حلقات قهوة على الخشب. عددتها مرتين.",
    ),
    "Il y a cinq chaises… Vous avez remarqué ?": (
        "There are five chairs… Did you notice?",
        "هناك خمسة كراسٍ… هل لاحظتم؟",
    ),
    "Cinq chaises. À qui est la dernière ?": (
        "Five chairs. Whose is the last one?",
        "خمسة كراسٍ. لمن الأخير؟",
    ),
    "Cinq cercles de café. Curieux, non ?": (
        "Five coffee rings. Curious, isn't it?",
        "خمس حلقات قهوة. غريب، أليس كذلك؟",
    ),
    "Tu ne dis rien, {nom}. C'est une stratégie, je suppose.": (
        "You're not saying anything, {nom}. A strategy, I suppose.",
        "كل هذا الصمت، يا {nom}. إنها خطة، على ما أظن.",
    ),
    "Tu regardes sans rien toucher, {nom}. Qu'est-ce que tu attends ?": (
        "You're watching without touching anything, {nom}. What are you waiting for?",
        "[nom:تنظر ولا تلمس|تنظرين ولا تلمسين] شيئًا، يا {nom}. ماذا [nom:تنتظر|تنتظرين]؟",
    ),
    "On cherche, nous. Et toi, {nom} ?": (
        "We're searching. What about you, {nom}?",
        "نحن نبحث. وأنت، يا {nom}؟",
    ),
    "{nom}… Tu es toujours avec nous ?": (
        "{nom}… Are you still with us?",
        "{nom}… هل ما زلت معنا؟",
    ),
    # --- Annonces ---
    "{Celui}-ci est authentique. Faites-moi confiance.": (
        "This one is genuine. Trust me.",
        "[doc:هذا أصلي|هذه أصلية]. ثقوا بي.",
    ),
    "Rien à redire sur {celui}-ci.": (
        "Nothing wrong with this one.",
        "لا اعتراض لي على [doc:هذا|هذه].",
    ),
    "Je {le} tiens pour authentique.": (
        "I consider it genuine.",
        "[doc:أعدّه أصليًا|أعدّها أصلية].",
    ),
    "{Celui}-ci me paraît solide.": (
        "This one looks solid to me.",
        "[doc:هذا يبدو لي سليمًا|هذه تبدو لي سليمة].",
    ),
    "{Celui}-là, c'est du vrai. On avance.": (
        "That one's real. Let's move.",
        "[doc:هذا حقيقي|هذه حقيقية]. لنتقدّم.",
    ),
    "{Celui}-là est bon. Suivant.": (
        "That one's good. Next.",
        "[doc:هذا سليم|هذه سليمة]. التالي.",
    ),
    "Je crois que {celui}-ci dit la vérité.": (
        "I think this one is telling the truth.",
        "أظن أن [doc:هذا يقول|هذه تقول] الحقيقة.",
    ),
    "{Celui}-ci… oui. J'y crois.": (
        "This one… yes. I believe it.",
        "[doc:هذا… نعم. أصدّقه|هذه… نعم. أصدّقها].",
    ),
    "Un faux. Une copie maladroite, d'ailleurs.": (
        "A forgery. A clumsy copy, too.",
        "تزوير. ونسخة رديئة أيضًا.",
    ),
    "{Celui}-ci est {faux}. N'y perdez pas votre temps.": (
        "This one is forged. Don't waste your time on it.",
        "[doc:هذا مزوّر|هذه مزوّرة]. لا تضيّعوا وقتكم.",
    ),
    "Oubliez {celui}-ci : c'est un faux.": (
        "Forget this one: it's a forgery.",
        "انسوا أمر [doc:هذا: إنه مزوّر|هذه: إنها مزوّرة].",
    ),
    "Il y a une erreur dans {celui}-ci. Ne {le} signez pas.": (
        "There's a mistake in this one. Don't sign it.",
        "في [doc:هذا خطأ. لا توقّعوه|هذه خطأ. لا توقّعوها].",
    ),
    "{Celui}-ci est {faux}. J'en réponds.": (
        "This one is forged. I'll answer for that.",
        "[doc:هذا مزوّر|هذه مزوّرة]. أتحمّل مسؤولية كلامي.",
    ),
    "{Celui}-là est {faux}.": ("That one's forged.", "[doc:هذا مزوّر|هذه مزوّرة]."),
    "Un faux. Écartez-{le}.": (
        "A forgery. Put it aside.",
        "تزوير. [doc:أبعدوه|أبعدوها].",
    ),
    "Quelque chose ne va pas dans {celui}-ci.": (
        "Something's wrong with this one.",
        "ثمة شيء غير طبيعي في [doc:هذا|هذه].",
    ),
    "Pas {celui}-ci… {Il} sonne faux.": (
        "Not this one… It doesn't ring true.",
        "ليس [doc:هذا… يبدو لي كاذبًا|هذه… تبدو لي كاذبة].",
    ),
    "Ce registre est faux.": ("That log is forged.", "هذا السجل مزوّر."),
    # --- Dépôts et retraits ---
    "Rien de personnel.": ("Nothing personal.", "لا شيء شخصي."),
    "Un secret de moins.": ("One secret fewer.", "نقص سرّ آخر."),
    "Ne me remerciez pas.": ("Don't thank me.", "لا داعي للشكر."),
    "Je {le} dépose. Que chacun vérifie.": (
        "I'm submitting it. Everyone should check.",
        "[doc:أقدّمه. ليتحقق منه|أقدّمها. ليتحقق منها] الجميع.",
    ),
    "Au suivant.": ("Next.", "التالي."),
    "Relisez-{le} avant de signer.": (
        "Read it again before you sign.",
        "[doc:أعيدوا قراءته|أعيدوا قراءتها] قبل التوقيع.",
    ),
    "Je {le} pose. Quelqu'un signe ?": (
        "Here it is. Anyone signing?",
        "[doc:ها هو|ها هي]. من يوقّع؟",
    ),
    "On perd du temps.": ("We're wasting time.", "نحن نضيّع الوقت."),
    "Voilà. Qu'on en finisse.": ("There. Let's get it over with.", "ها هي. لننتهِ من هذا."),
    "Il faut bien que quelqu'un le fasse.": (
        "Someone has to do it.",
        "لا بد أن يفعلها أحد.",
    ),
    "Je {le} laisse ici. Prenez le temps de regarder.": (
        "I'm leaving it here. Take your time to look.",
        "[doc:أتركه|أتركها] هنا. خذوا وقتكم في النظر.",
    ),
    "Voilà… J'espère ne blesser personne.": (
        "There… I hope I'm not hurting anyone.",
        "تفضّلوا… أرجو ألا أجرح أحدًا.",
    ),
    "Voilà qui ne fâchera personne.": (
        "That shouldn't upset anyone.",
        "هذا لن يُغضب أحدًا.",
    ),
    "{Il} ne désigne personne. Je {le} pose quand même.": (
        "It doesn't point to anyone. I'm submitting it anyway.",
        "[doc:لا يشير إلى أحد. أقدّمه|لا تشير إلى أحد. أقدّمها] مع ذلك.",
    ),
    "{Mention}. Affaire classée.": ("{mention}. Case closed.", "{mention}. أُغلقت القضية."),
    "Au moins, {celui}-ci ne blesse personne.": (
        "At least this one doesn't hurt anyone.",
        "على الأقل، [doc:هذا لا يجرح|هذه لا تجرح] أحدًا.",
    ),
    "{Lettre} n'accuse personne. C'est ce qui me gêne.": (
        "It doesn't accuse anyone, {lettre}. That's what bothers me.",
        "{lettre} لا تتهم أحدًا. وهذا ما يزعجني.",
    ),
    "Personne n'est accusé… Tu ne trouves pas ça étrange ?": (
        "Nobody's accused… Don't you find that strange?",
        "لا أحد متهم… ألا [you:تجد|تجدين] هذا غريبًا؟",
    ),
    "Je me méfie de ce qui ne dérange personne.": (
        "I'm wary of things that bother nobody.",
        "أحذر مما لا يزعج أحدًا.",
    ),
    "Pas {celui}-là. Pas encore.": ("Not that one. Not yet.", "ليس [doc:هذا|هذه]. ليس بعد."),
    "Je {le} retire. Il faut revérifier.": (
        "I'm withdrawing it. We need to check again.",
        "[doc:أسحبه|أسحبها]. يجب التحقق من جديد.",
    ),
    "Non. Je {le} reprends.": ("No. I'm taking it back.", "لا. [doc:أستعيده|أستعيدها]."),
    "Attendez… pas {celui}-là.": ("Wait… not that one.", "انتظروا… ليس [doc:هذا|هذه]."),
    "V. M. Inutile de chercher. C'est mon plan.": (
        "V. M. No need to look any further. It's my plan.",
        "ف. م. لا داعي للبحث. إنه مخططي.",
    ),
    "L. V. C'est moi qui ai rédigé ce rapport.": (
        "L. V. I'm the one who wrote this report.",
        "ل. ف. أنا من كتبت هذا التقرير.",
    ),
    "C'est mon nom. Signez.": ("That's my name. Sign it.", "هذا اسمي. وقّعوا."),
    "C'est ma main, sur son épaule.": (
        "That's my hand, on that shoulder.",
        "هذه يدي، على كتفه.",
    ),
    "Quel courage. Je signe.": ("Such courage. I'll sign.", "يا للشجاعة. سأوقّع."),
    "Je signe. C'était bien joué.": ("I'll sign. Well played.", "سأوقّع. كانت لعبة ذكية."),
    "C'est noté. Et c'est vrai.": ("Noted. And it's true.", "سُجّل. وهو صحيح."),
    "Je signe. Merci de l'avoir dit toi-même.": (
        "I'll sign. Thank you for saying it yourself.",
        "سأوقّع. شكرًا لأنك قلت ذلك بنفسك.",
    ),
    "Je signe. On n'en parle plus.": (
        "I'll sign. We won't mention it again.",
        "سأوقّع. ولن نتحدث عنه بعد الآن.",
    ),
    "Signé. Le plus dur est fait.": (
        "Signed. The hardest part is done.",
        "وقّعت. انتهى الأصعب.",
    ),
    "Je signe. Pas contre toi. Avec toi.": (
        "I'll sign. Not against you. With you.",
        "سأوقّع. ليس ضدك. بل معك.",
    ),
    "C'est signé. Tu peux respirer, maintenant.": (
        "It's signed. You can breathe now.",
        "وقّعت. يمكنك أن [you:تتنفس|تتنفسي] الآن.",
    ),
    # --- Le vote ---
    "Ce faux, {nom}, c'est toi qui l'as {acte}. Les faits sont là.": (
        "That forgery, {nom}: you {acte} it. Those are the facts.",
        "تلك الوثيقة المزوّرة، يا {nom}، أنت من {acte}. هذه هي الوقائع.",
    ),
    "C'est toi qui as {acte} ce faux, {nom}. L'avais-tu lu ?": (
        "You're the one who {acte} that forgery, {nom}. Had you read it?",
        "الوثيقة المزوّرة، أنت من {acte}، يا {nom}. هل كنت قد قرأتها؟",
    ),
    "Tu as {acte} un faux, {nom}. Assume.": (
        "You {acte} a forgery, {nom}. Own it.",
        "وثيقة مزوّرة، وأنت من {acte}، يا {nom}. هذه مسؤوليتك.",
    ),
    "Tu ne savais pas que c'était un faux… N'est-ce pas, {nom} ?": (
        "You didn't know it was a forgery… Did you, {nom}?",
        "لم [nom:تكن تعلم|تكوني تعلمين] أنها مزوّرة… أليس كذلك، يا {nom}؟",
    ),
    "déposé": ("submitted", "قدّمتها"),
    "signé": ("signed", "وقّعتها"),
    "Quand il fallait revenir, {nom} n'est pas revenu{f}. Songez-y.": (
        "When it was time to go back, {nom} didn't. Think about it.",
        "حين وجبت العودة، لم [nom:يعد|تعد] {nom}. فكّروا في ذلك.",
    ),
    "{nom} a passé la porte sans moi. C'est un fait.": (
        "{nom} went through the door without me. That's a fact.",
        "[nom:عبر|عبرت] {nom} الباب من دوني. هذه حقيقة.",
    ),
    "Tu m'as déjà laissé derrière, {nom}. Chacun son tour.": (
        "You already left me behind once, {nom}. Now it's your turn.",
        "تركتني خلفك من قبل، يا {nom}. لكلٍّ دوره.",
    ),
    "Tu ne m'as pas attendue, {nom}. Je n'ai pas oublié.": (
        "You didn't wait for me, {nom}. I haven't forgotten.",
        "لم [nom:تنتظرني|تنتظريني]، يا {nom}. ولم أنسَ.",
    ),
    "Le mensonge est une habitude, {nom}. Tu l'as montré en bas.": (
        "Lying is a habit, {nom}. You proved it downstairs.",
        "الكذب عادة، يا {nom}. وقد أثبت ذلك في الأسفل.",
    ),
    "Tu m'as déjà menti, {nom}. Pourquoi te croirais-je ce soir ?": (
        "You've already lied to me, {nom}. Why should I believe you tonight?",
        "كذبت عليّ من قبل، يا {nom}. فلماذا أصدّقك الليلة؟",
    ),
    "Tu m'as menti en bas, {nom}. Ça se paie.": (
        "You lied to me downstairs, {nom}. That has a price.",
        "كذبت عليّ في الأسفل، يا {nom}. ولهذا ثمن.",
    ),
    "J'aimerais te croire, {nom}. Mais tu m'as déjà menti.": (
        "I'd like to believe you, {nom}. But you've lied to me before.",
        "أودّ أن أصدّقك، يا {nom}. لكنك كذبت عليّ من قبل.",
    ),
    "Tu as gardé mon dossier, {nom}. À quoi devait-il servir ?": (
        "You kept my file, {nom}. What was it for?",
        "احتفظت بملفي، يا {nom}. لأي غرض؟",
    ),
    "Mon dossier est encore dans ta poche, {nom}. Pourquoi ?": (
        "My file is still in your pocket, {nom}. Why?",
        "ملفي ما زال في جيبك، يا {nom}. لماذا؟",
    ),
    "Tu as gardé mon dossier, {nom}. Je déteste le chantage.": (
        "You kept my file, {nom}. I hate blackmail.",
        "احتفظت بملفي، يا {nom}. وأنا أكره الابتزاز.",
    ),
    "Tu as gardé mon dossier… Tu comptais t'en servir, {nom} ?": (
        "You kept my file… Were you planning to use it, {nom}?",
        "احتفظت بملفي… هل [nom:كنت تنوي|كنت تنوين] استعماله، يا {nom}؟",
    ),
    "Nous avons trop réfléchi. Voilà le prix.": (
        "We thought too long. This is the price.",
        "أطلنا التفكير. وهذا هو الثمن.",
    ),
    "Il nous manquait du temps, pas des preuves.": (
        "We were short of time, not evidence.",
        "كان ينقصنا الوقت، لا الأدلة.",
    ),
    "On a trop parlé. Maintenant, il faut choisir.": (
        "We talked too much. Now we have to choose.",
        "تكلّمنا أكثر من اللازم. والآن يجب أن نختار.",
    ),
    "Je ne veux choisir personne…": (
        "I don't want to choose anyone…",
        "لا أريد أن أختار أحدًا…",
    ),
    "On m'a trompé, comme vous tous.": (
        "I was fooled, like all of you.",
        "خُدعت، مثلكم جميعًا.",
    ),
    "Une erreur m'a échappé. Je l'assume.": (
        "I missed a mistake. I take responsibility.",
        "فاتني خطأ. وأنا أتحمّل مسؤوليته.",
    ),
    "C'est vrai. Je ne vais pas supplier.": (
        "It's true. I'm not going to beg.",
        "هذا صحيح. ولن أتوسّل.",
    ),
    "Je croyais bien faire… Je vous le jure.": (
        "I thought I was doing the right thing… I swear.",
        "ظننت أنني أفعل الصواب… أقسم لكم.",
    ),
    "Et c'est moi qu'on accuse. Quelle surprise.": (
        "And I'm the one accused. What a surprise.",
        "وأنا المتهم إذن. يا للمفاجأة.",
    ),
    "C'est exact. Cela ne fait pas de moi la coupable.": (
        "That's correct. It doesn't make me the guilty one.",
        "هذا دقيق. لكنه لا يجعلني المذنبة.",
    ),
    "Et alors ? Votez.": ("So what? Vote.", "وماذا في ذلك؟ صوّتوا."),
    "Je sais… Je ne me défendrai pas.": (
        "I know… I won't defend myself.",
        "أعرف… لن أدافع عن نفسي.",
    ),
    "Tu as ma parole, {nom}. Elle tient encore.": (
        "You have my word, {nom}. It still stands.",
        "لك كلمتي، يا {nom}. وما زالت قائمة.",
    ),
    "Je t'ai donné ma parole, {nom}. Elle tient.": (
        "I gave you my word, {nom}. It stands.",
        "أعطيتك كلمتي، يا {nom}. وهي قائمة.",
    ),
    "J'ai donné ma parole, {nom}. Je la tiens.": (
        "I gave my word, {nom}. I'm keeping it.",
        "أعطيت كلمتي، يا {nom}. وأنا أفي بها.",
    ),
    "J'ai promis de t'épargner, {nom}. Je tiendrai.": (
        "I promised to spare you, {nom}. I will.",
        "وعدت ألا أصوّت ضدك، يا {nom}. وسأفي.",
    ),
    "Bien joué. Je n'aurais pas fait mieux.": (
        "Well played. I couldn't have done better.",
        "أحسنتم اللعب. ما كنت لأفعل أفضل.",
    ),
    "Et demain, qui accuserez-vous ?": (
        "And tomorrow, who will you accuse?",
        "وغدًا، من ستتهمون؟",
    ),
    "Relisez tout. Je vous en prie, relisez tout.": (
        "Read it all again. Please, read it all again.",
        "أعيدوا قراءة كل شيء. أرجوكم، كل شيء.",
    ),
    "Notez au moins l'heure exacte.": (
        "At least write down the exact time.",
        "دوّنوا الساعة بدقة، على الأقل.",
    ),
    "Ne restez pas là à me regarder. Avancez.": (
        "Don't just stand there looking at me. Move on.",
        "لا تقفوا هنا تنظرون إليّ. تقدّموا.",
    ),
    "Je ne vous dois plus rien.": (
        "I don't owe you anything any more.",
        "لم أعد مدينًا لكم بشيء.",
    ),
    "Fermez les yeux. Ce sera plus facile.": (
        "Close your eyes. It will be easier.",
        "أغمضوا أعينكم. سيكون ذلك أسهل.",
    ),
    "Ne vous disputez pas… Pas pour moi.": (
        "Don't fight… Not over me.",
        "لا تتشاجروا… ليس من أجلي.",
    ),
    "Continuons. Regarder en bas ne sert à rien.": (
        "Let's go on. There's no use looking down.",
        "لنواصل. لا فائدة من النظر إلى الأسفل.",
    ),
    "Une chaise vide de plus.": ("One more empty chair.", "كرسي فارغ آخر."),
    "J'ai voté. Je ne dirai pas que c'était juste.": (
        "I voted. I won't say it was fair.",
        "صوّتُّ. ولن أقول إن ذلك كان عدلًا.",
    ),
    "La décision est prise. Elle ne me plaît pas.": (
        "The decision is made. I don't like it.",
        "اتُّخذ القرار. وهو لا يعجبني.",
    ),
    "C'est fait. On avance.": ("It's done. Let's move.", "انتهى الأمر. لنتقدّم."),
    "Ne regardez pas en bas.": ("Don't look down.", "لا تنظروا إلى الأسفل."),
    "{nom}… Pardon.": ("{nom}… I'm sorry.", "{nom}… سامحنا."),
    "Dites-moi que c'est un cauchemar.": (
        "Tell me this is a nightmare.",
        "قولوا لي إن هذا كابوس.",
    ),
    # --- À deux ---
    "Il y a cinq chaises… Tu as remarqué ?": (
        "There are five chairs… Did you notice?",
        "هناك خمسة كراسٍ… هل لاحظت؟",
    ),
    "Je cherche, moi. Et toi, {nom} ?": (
        "I'm searching. What about you, {nom}?",
        "أنا أبحث. وأنت، يا {nom}؟",
    ),
    "{nom}… Tu es toujours avec moi ?": (
        "{nom}… Are you still with me?",
        "{nom}… هل ما زلت معي؟",
    ),
    "{Celui}-ci est authentique. Fais-moi confiance.": (
        "This one is genuine. Trust me.",
        "[doc:هذا أصلي|هذه أصلية]. [you:ثق|ثقي] بي.",
    ),
    "{Celui}-ci est {faux}. N'y perds pas ton temps.": (
        "This one is forged. Don't waste your time on it.",
        "[doc:هذا مزوّر|هذه مزوّرة]. لا [you:تضيّع|تضيّعي] وقتك.",
    ),
    "Oublie {celui}-ci : c'est un faux.": (
        "Forget this one: it's a forgery.",
        "[you:انسَ|انسي] أمر [doc:هذا: إنه مزوّر|هذه: إنها مزوّرة].",
    ),
    "Il y a une erreur dans {celui}-ci. N'y touche pas.": (
        "There's a mistake in this one. Don't touch it.",
        "في [doc:هذا|هذه] خطأ. لا [you:تلمس|تلمسي] شيئًا.",
    ),
    "Un faux. Laisse-{le} de côté.": (
        "A forgery. Leave it aside.",
        "تزوير. الأفضل [doc:تركه|تركها] جانبًا.",
    ),
    "Ne me remercie pas.": ("Don't thank me.", "لا شكر على واجب."),
    "Je {le} pose. Une objection ?": (
        "Here it is. Any objection?",
        "[doc:ها هو|ها هي]. هل من اعتراض؟",
    ),
    "Je {le} dépose. Vérifie, si tu veux.": (
        "I'm submitting it. Check, if you like.",
        "[doc:أقدّمه|أقدّمها]. يمكنك التحقق، إن أردت.",
    ),
    "Relis-{le} tant qu'il est temps.": (
        "Read it again while there's time.",
        "[you:أعد|أعيدي] [doc:قراءته|قراءتها] قبل فوات الأوان.",
    ),
    "Je {le} laisse ici. Prends le temps de regarder.": (
        "I'm leaving it here. Take your time to look.",
        "[doc:أتركه|أتركها] هنا. [you:خذ|خذي] وقتك في النظر.",
    ),
    "Attends… pas {celui}-là.": (
        "Wait… not that one.",
        "[you:انتظر|انتظري]… ليس [doc:هذا|هذه].",
    ),
    "C'est mon nom. Voilà.": ("That's my name. There.", "هذا اسمي. هذا كل شيء."),
    # --- Gestes : la page écrit le prénom juste avant ---
    "ajuste sa manche.": ("adjusts his sleeve.", "يعدّل كمّه."),
    "tapote deux fois son stylo.": ("taps her pen twice.", "تنقر بقلمها مرتين."),
    "tourne le dos à la porte.": ("turns his back to the door.", "يدير ظهره للباب."),
    "serre son pendentif.": ("clutches her pendant.", "تشدّ على قلادتها."),
    "Ta manche était déjà droite, Victor.": (
        "Your sleeve was already straight, Victor.",
        "كان كمّك مستقيمًا من قبل، يا فيكتور.",
    ),
    "Tu touches encore ta manche, Victor… Tout va bien ?": (
        "You're touching your sleeve again, Victor… Is everything all right?",
        "تلمس كمّك مجددًا، يا فيكتور… هل كل شيء بخير؟",
    ),
    "Laisse cette manche tranquille et regarde-moi.": (
        "Leave that sleeve alone and look at me.",
        "اترك هذا الكمّ وانظر إليّ.",
    ),
    "Deux petits coups de stylo. Un souci, Lena ?": (
        "Two little taps of the pen. Something wrong, Lena?",
        "نقرتان صغيرتان بالقلم. هل من مشكلة، يا لينا؟",
    ),
    "Ton stylo, Lena… Tu es inquiète ?": (
        "Your pen, Lena… Are you worried?",
        "قلمك، يا لينا… هل أنت قلقة؟",
    ),
    "Pose ce stylo, Lena.": ("Put that pen down, Lena.", "ضعي هذا القلم، يا لينا."),
    "Tu tournes le dos à la porte, Adrian.": (
        "You're turning your back to the door, Adrian.",
        "أنت تدير ظهرك للباب، يا أدريان.",
    ),
    "La porte, Adrian. Tu viens de lui tourner le dos.": (
        "The door, Adrian. You just turned your back on it.",
        "الباب، يا أدريان. لقد أدرت ظهرك له للتو.",
    ),
    "Curieux. Tu ne regardes plus la porte, Adrian.": (
        "Curious. You're not looking at the door any more, Adrian.",
        "غريب. لم تعد تنظر إلى الباب، يا أدريان.",
    ),
    "Ce pendentif doit t'être précieux, Emma. Tu le serres si fort.": (
        "That pendant must be precious to you, Emma. You're holding it so tightly.",
        "لا بد أن هذه القلادة غالية عليك، يا إيما. تشدّين عليها بقوة.",
    ),
    "Ta main est sur ton pendentif, Emma. Pourquoi maintenant ?": (
        "Your hand is on your pendant, Emma. Why now?",
        "يدك على قلادتك، يا إيما. لماذا الآن؟",
    ),
    "Lâche ce pendentif, Emma. Qu'est-ce qui se passe ?": (
        "Let go of that pendant, Emma. What's going on?",
        "اتركي هذه القلادة، يا إيما. ما الذي يحدث؟",
    ),
    # --- Échanges : l'ouverture ---
    "Quelqu'un était ici il y a quelques minutes.": (
        "Someone was here a few minutes ago.",
        "كان أحد هنا قبل دقائق.",
    ),
    "Cette tasse est chaude. Quelqu'un vient de partir.": (
        "This cup is warm. Someone just left.",
        "هذا الفنجان دافئ. غادر أحدهم للتو.",
    ),
    "Il y a encore de la vapeur. On nous attendait.": (
        "There's still steam. We were expected.",
        "ما زال البخار يتصاعد. كانوا ينتظروننا.",
    ),
    "Alors il nous observe.": ("Then they're watching us.", "إذن هو يراقبنا."),
    "Et on nous écoute, sans doute.": (
        "And listening to us, no doubt.",
        "ويستمع إلينا أيضًا، بلا شك.",
    ),
    "Une tasse est encore chaude.": ("One cup is still warm.", "ثمة فنجان ما زال دافئًا."),
    "Aucune poussière. Quelqu'un entretient cette salle.": (
        "No dust. Someone looks after this room.",
        "لا غبار. أحدهم يعتني بهذه القاعة.",
    ),
    "Ça sent le café… Quelqu'un vit ici ?": (
        "It smells of coffee… Does someone live here?",
        "أشمّ رائحة قهوة… هل يعيش أحد هنا؟",
    ),
    "Pas un grain de poussière. Quelqu'un vient ici.": (
        "Not a speck of dust. Someone comes here.",
        "ولا ذرة غبار. أحدهم يأتي إلى هنا.",
    ),
    "Alors qu'il se montre.": ("Then let them show themselves.", "إذن فليُظهر نفسه."),
    "Un hôte discret. J'apprécie.": (
        "A discreet host. I appreciate that.",
        "مضيف متكتّم. يعجبني ذلك.",
    ),
    "J'aimerais savoir qui…": ("I'd like to know who…", "أودّ أن أعرف من هو…"),
    "Les lampes s'allument devant nous. On nous guide.": (
        "The lamps are lighting up ahead of us. We're being led.",
        "المصابيح تضيء أمامنا. أحدهم يقودنا.",
    ),
    "Les lampes suivent nos pas. Quelqu'un les commande.": (
        "The lamps follow our steps. Someone's controlling them.",
        "المصابيح تتبع خطواتنا. أحدهم يتحكم بها.",
    ),
    "Toutes ces lampes, rien que pour nous. Quel accueil.": (
        "All these lamps, just for us. What a welcome.",
        "كل هذه المصابيح، من أجلنا وحدنا. يا له من استقبال.",
    ),
    "Ou bien on nous surveille…": ("Or we're being watched…", "أو ربما يراقبوننا…"),
    "Dans ce cas, soyons présentables.": (
        "In that case, let's look presentable.",
        "في هذه الحالة، لنظهر بمظهر لائق.",
    ),
    "Reste à savoir qui.": ("The question is who.", "يبقى أن نعرف من."),
    # --- Échanges : la dernière place ---
    "Quatre vérités, trois places. Qui veut rester dans l'ombre ?": (
        "Four truths, three places. Who wants to stay in the shadows?",
        "أربع حقائق، وثلاثة أماكن. من يريد أن يبقى في الظل؟",
    ),
    "Il reste une seule place. Lequel de nous se cache encore ?": (
        "There's only one place left. Which of us is still hiding?",
        "بقي مكان واحد. من منا ما زال يختبئ؟",
    ),
    "Plus qu'une place. Qui n'a toujours rien dit ?": (
        "One place left. Who still hasn't said anything?",
        "لم يبقَ إلا مكان واحد. من الذي لم يتكلم بعد؟",
    ),
    "Celui qui répondra le premier.": ("Whoever answers first.", "أول من يجيب."),
    "Celui qui pose la question.": ("Whoever is asking.", "من يطرح السؤال."),
    "Celui qui a le plus à perdre.": (
        "Whoever has the most to lose.",
        "من لديه أكثر ما يخسره.",
    ),
    "Une place. Après, c'est fini. Qui se décide ?": (
        "One place. Then it's over. Who's it going to be?",
        "مكان واحد. وبعده ينتهي كل شيء. من سيحسم أمره؟",
    ),
    "Il ne reste qu'une place… Quelqu'un veut parler ?": (
        "There's only one place left… Does anyone want to speak?",
        "لم يبقَ إلا مكان واحد… هل يريد أحد أن يتكلم؟",
    ),
    "Une dernière place. Des volontaires ?": (
        "One last place. Any volunteers?",
        "مكان أخير. هل من متطوّعين؟",
    ),
    "Celui qui se tait a déjà répondu.": (
        "Whoever stays silent has already answered.",
        "من يصمت فقد أجاب.",
    ),
    "Je cède volontiers mon tour.": (
        "I gladly give up my turn.",
        "أتنازل عن دوري بكل سرور.",
    ),
    "Personne ne répond… C'est déjà une réponse.": (
        "Nobody's answering… That's an answer in itself.",
        "لا أحد يجيب… وهذا جواب بحد ذاته.",
    ),
    # --- Échanges : la révélation ---
    "On ne se connaissait pas.": ("We didn't know each other.", "لم نكن نعرف بعضنا."),
    "Nous étions des inconnus… non ?": (
        "We were strangers… weren't we?",
        "كنا غرباء… أليس كذلك؟",
    ),
    "On ne s'était jamais croisés.": ("We'd never met.", "لم نلتقِ من قبل قط."),
    "C'est ce qu'on nous a dit.": ("That's what we were told.", "هذا ما قيل لنا."),
    "Alors on nous a menti.": ("Then we were lied to.", "إذن كذبوا علينا."),
    "Alors pourquoi ma main est-elle sur son épaule ?": (
        "Then why is my hand on that shoulder?",
        "إذن لماذا يدي على كتفه؟",
    ),
    "Cette main, sur son épaule… C'est la mienne.": (
        "That hand, on that shoulder… It's mine.",
        "تلك اليد، على كتفه… إنها يدي.",
    ),
    "Je n'ai jamais posé pour cette photo.": (
        "I never posed for this photo.",
        "لم أقف يومًا لهذه الصورة.",
    ),
    "Je n'ai aucun souvenir de cette photo. Aucun.": (
        "I have no memory of this photo. None.",
        "لا أتذكر هذه الصورة. إطلاقًا.",
    ),
    "La photo est authentique. C'est ce qui me fait peur.": (
        "The photo is genuine. That's what scares me.",
        "الصورة أصلية. وهذا ما يخيفني.",
    ),
    "Et pourtant, nous y sommes.": ("And yet, there we are.", "ومع ذلك، نحن فيها."),
    "Elle ment. Il faut qu'elle mente.": (
        "It's lying. It has to be lying.",
        "إنها تكذب. يجب أن تكون كاذبة.",
    ),
    "Qui est le cinquième ?": ("Who's the fifth?", "من هو الخامس؟"),
    "Il manque quelqu'un. Qui ?": ("Someone's missing. Who?", "ينقصنا أحد. من؟"),
    "Il y avait une cinquième personne. Qui ?": (
        "There was a fifth person. Who?",
        "كان هناك شخص خامس. من؟",
    ),
    "Quelqu'un qu'on nous a fait oublier.": (
        "Someone we were made to forget.",
        "شخص جعلونا ننساه.",
    ),
    "Quelqu'un dont on a voulu effacer le visage.": (
        "Someone whose face was meant to be erased.",
        "شخص أرادوا محو وجهه.",
    ),
    "Quelqu'un que je connaissais. Je le sens.": (
        "Someone I knew. I can feel it.",
        "شخص كنت أعرفه. أشعر بذلك.",
    ),
}

SCENES: Translations = {  # floor_02/scenes.py
    "Faux.": ("Forgery.", "مزوّرة."),
    "Le bureau ferme.": ("The desk is closing.", "المكتب يُغلق."),
    "Cinq entrées. Quatre sorties.": ("Five entries. Four exits.", "دخل خمسة. خرج أربعة."),
    "Trois documents. Authentiques.": ("Three documents. Genuine.", "ثلاث وثائق. أصلية."),
    "Trois places. Rien que des vérités.": (
        "Three places. Nothing but truths.",
        "ثلاثة أماكن. للحقائق وحدها.",
    ),
    "J'attends trois documents. Aucun faux.": (
        "I await three documents. No forgeries.",
        "أنتظر ثلاث وثائق. بلا أي تزوير.",
    ),
    "Ce sera relu.": ("This will be reread.", "سيُقرأ هذا من جديد."),
    "Cela aussi sera relu.": ("This too will be reread.", "وهذا أيضًا سيُقرأ من جديد."),
    "Tout sera relu.": ("Everything will be reread.", "كل شيء سيُقرأ من جديد."),
    "Tout est rangé comme vous l'auriez fait.": (
        "Everything is arranged just as you would have done it.",
        "كل شيء مرتّب كما كنت سترتّبه أنت.",
    ),
    "Au fond, un bureau garde la sortie : elle ne s'ouvrira que pour des documents "
    "authentiques. Sur une étagère, un dossier scellé vous attend. Il porte un nom, et "
    "ce n'est pas le vôtre : c'est celui {of_name}.": (
        "At the far end, a desk guards the exit: it will open only for genuine documents. On a "
        "shelf, a sealed file is waiting for you. There is a name on it, and it is not yours: it "
        "is {name}'s.",
        "في آخر القاعة مكتب يحرس المخرج: لن يُفتح إلا بوثائق أصلية. وعلى أحد الرفوف ملف مختوم "
        "ينتظرك. عليه اسم، وليس اسمك: إنه اسم {name}.",
    ),
    "L'un de vous doit descendre.": ("One of you must go down.", "يجب أن يسقط واحد منكم."),
    "Aucun faux n'a été archivé, mais le temps a manqué. {must_choose}": (
        "No forgery was archived, but time ran out. {must_choose}",
        "لم تُؤرشف أي وثيقة مزوّرة، لكن الوقت نفد. {must_choose}",
    ),
    "Vous l'avez déposé{e}": ("You submitted it", "أنت من قدّمتها"),
    "{name} l'a déposé{e}": ("{name} submitted it", "[name:قدّمها|قدّمتها] {name}"),
    "vous l'avez signé{e}": ("you signed it", "وأنت من وقّعتها"),
    "{name} l'a signé{e}": ("{name} signed it", "[name:ووقّعها|ووقّعتها] {name}"),
    "{title} : c'était un faux. {deposited}, {signed}. {votes} {must_choose}": (
        "{title}: it was a forgery. {deposited}, {signed}. {votes} {must_choose}",
        "{title}: كانت وثيقة مزوّرة. {deposited}، {signed}. {votes} {must_choose}",
    ),
    "Chacun des deux porte déjà une voix.": (
        "Each of them already has one vote.",
        "وعلى كل منهما صوت من الآن.",
    ),
    "Chacun des deux porte déjà {count} voix.": (
        "Each of them already has {count} votes.",
        "وعلى كل منهما {count} أصوات من الآن.",
    ),
    "Cinq personnes. Le cinquième visage est arraché. Son poignet est tendu, comme les vôtres "
    "dans le dortoir. Derrière le groupe, une horloge : 03:17.": (
        "Five people. The fifth face has been torn off. The wrist is held out, like yours in the "
        "dormitory. Behind the group, a clock: 03:17.",
        "خمسة أشخاص. الوجه الخامس ممزّق. ومعصمه ممدود، كما كانت معاصمكم في المهجع. "
        "وخلف المجموعة ساعة: 03:17.",
    ),
}

TEXTS: Translations = {**SCREEN, **LINES, **SCENES}
