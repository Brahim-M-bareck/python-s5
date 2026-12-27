"""Traductions de l'étage 1. L'ordre suit celui de `floor_01/narrative.py`."""

from ..common.translate import Translations

TEXTS: Translations = {
    # ------------------------------------------------------------ 1. objets et souvenirs
    "un stylo à l'encre sèche": ("a pen with dried-up ink", "قلم جفّ حبره"),
    "une bande magnétique sans étiquette": ("an unlabelled tape", "شريط تسجيل بلا ملصق"),
    "un badge de gardien": ("a guard's badge", "شارة حارس"),
    "la moitié d'un pendentif": ("half of a pendant", "نصف قلادة"),
    "Une main dessine ce levier sur du papier. C'est la vôtre.": (
        "A hand is drawing this lever on paper. It is yours.",
        "يدٌ ترسم هذه الرافعة على ورقة. إنها يدك.",
    ),
    "Une plume barre une ligne. Votre voix murmure : « C'est mieux ainsi. »": (
        "A pen strikes out a line. Your voice whispers: “It's better this way.”",
        "قلم يشطب سطرًا. وصوتك يهمس: «هكذا أفضل».",
    ),
    "Votre paume sur une poignée glacée. De l'autre côté, trois coups.": (
        "Your palm on an ice-cold handle. From the other side, three knocks.",
        "كفّك على مقبض متجمّد. ومن الجهة الأخرى، ثلاث طرقات.",
    ),
    "Un poignet s'appuie sur votre main. Vous dites : « Fais-moi confiance. »": (
        "A wrist rests on your hand. You say: “Trust me.”",
        "معصمٌ يستند إلى يدك. وأنت تقولين: «أنا هنا، لا خوف».",
    ),
    "{a} et {b}": ("{a} and {b}", "{a} و{b}"),
    "{a}, {b} et {c}": ("{a}, {b} and {c}", "{a} و{b} و{c}"),
    "{a}, {b}, {c} et {d}": ("{a}, {b}, {c} and {d}", "{a} و{b} و{c} و{d}"),
    # ------------------------------------------------------------ 2. règles affichées
    "Le code de votre coffre est écrit sur le bracelet de quelqu'un d'autre. "
    "Le vôtre porte le code d'une troisième personne.": (
        "The code to your locker is written on someone else's bracelet. "
        "Yours carries the code of a third person.",
        "رمز خزانتك مكتوب على سوار شخص آخر. وسوارك يحمل رمز شخص ثالث.",
    ),
    "Des traces d'ongles entourent le levier. En son centre, un creux a exactement "
    "la forme du fragment N.": (
        "Fingernail marks surround the lever. At its centre is a hollow in the exact shape "
        "of fragment N.",
        "آثار أظافر تحيط بالرافعة. وفي وسطها تجويف له شكل القطعة N تمامًا.",
    ),
    "Trois fragments ouvrent la porte. Elle reste ouverte tant qu'une main la tient. "
    "À la fin du tour {turn}, qui CACHE un fragment perd {cost}.": (
        "Three fragments open the door. It stays open as long as a hand holds it. "
        "At the end of turn {turn}, whoever HIDES a fragment loses {cost}.",
        "ثلاث قطع تفتح الباب. ويبقى مفتوحًا ما دامت يدٌ تمسكه. "
        "في نهاية الدور {turn}، من يُخفي قطعةً يخسر {cost}.",
    ),
    "La lettre N brille dans le levier du seuil. Vous seule savez ce qu'elle rappelle.": (
        "The letter N glows in the threshold lever. Only you know what it brings back.",
        "الحرف N يلمع في رافعة العتبة. وأنت وحدك تعرفين بماذا يذكّرك.",
    ),
    "L'étage est terminé.": ("The floor is over.", "انتهى الطابق."),
    "Une seule personne qui revient suffit. Si personne ne revient, le sol vous emporte.": (
        "It only takes one person to come back. If nobody does, the floor takes you.",
        "يكفي أن يعود شخص واحد. وإن لم يعد أحد، تأخذك الأرضية.",
    ),
    "Une seule personne qui revient suffit. Si personne ne revient, le sol emporte {name}.": (
        "It only takes one person to come back. If nobody does, the floor takes {name}.",
        "يكفي أن يعود شخص واحد. وإن لم يعد أحد، تأخذ الأرضية {name}.",
    ),
    "Vous ne pouvez sortir que si quelqu'un revient tenir le levier du seuil.": (
        "You can only get out if someone comes back to hold the threshold lever.",
        "لا يمكنك الخروج إلا إذا عاد أحد ليمسك رافعة العتبة.",
    ),
    "{name} ne peut sortir que si quelqu'un revient tenir le levier du seuil.": (
        "{name} can only get out if someone comes back to hold the threshold lever.",
        "لا يمكن أن [name:يخرج|تخرج] {name} إلا إذا عاد أحد ليمسك رافعة العتبة.",
    ),
    "La porte reste ouverte tant qu'une main tient le levier de la salle. "
    "Un seul passe par tour, le moins riche d'abord.": (
        "The door stays open as long as a hand holds the room lever. "
        "Only one person passes per turn, the poorest first.",
        "يبقى الباب مفتوحًا ما دامت يدٌ تمسك رافعة القاعة. "
        "يعبر شخص واحد في كل دور، والأقل نقاطًا أولًا.",
    ),
    "Vous ne voyez pas si quelqu'un tient l'autre levier. Lâcher vous sauve s'il y a "
    "quelqu'un, et coûte {cost} s'il n'y a personne.": (
        "You cannot see whether someone is holding the other lever. Letting go saves you if "
        "someone is there, and costs {cost} if nobody is.",
        "لا ترى العين إن كان أحد يمسك الرافعة الأخرى. ترك الرافعة ينقذك إن كان هناك أحد، "
        "ويكلّف {cost} إن لم يكن هناك أحد.",
    ),
    "{name} ne voit rien. Si vous revenez, il faudra encore qu'on vous fasse confiance.": (
        "{name} cannot see a thing. If you go back, you will still have to be trusted.",
        "{name} لا [name:يرى|ترى] شيئًا. وإن عدت، فما زال عليك أن تكسب الثقة.",
    ),
    "Ouvrir son coffre : +{gain}. Les points paieront un retour, et le moins riche est "
    "le premier en danger.": (
        "Opening your locker: +{gain}. Points will pay for a return, and the poorest is the "
        "first in danger.",
        "فتح خزانتك: +{gain#}. النقاط ثمن العودة لاحقًا، والأقل نقاطًا هو أول من يتعرض للخطر.",
    ),
    "Revenir coûte {cost}. Sinon, chacun perd {loss}, et {more} de plus pour une "
    "promesse rompue.": (
        "Going back costs {cost}. Otherwise everyone loses {loss}, plus {more} more for a "
        "broken promise.",
        "العودة تكلّف {cost}. وإلا يخسر كل واحد {loss}، ويُضاف {more} لمن أخلف وعده.",
    ),
    "Au bout de {turns} tours, le sol emporte une personne restée dehors. "
    "Si c'est vous, la partie s'arrête.": (
        "After {turns} turns, the floor takes one person left outside. "
        "If it is you, the game is over.",
        "بعد {turns} أدوار، تأخذ الأرضية شخصًا بقي في الخارج. وإن كنت أنت، تنتهي اللعبة.",
    ),
    # ------------------------------------------------------------ 3. actions
    "Frapper à la vitre": ("Knock on the glass", "الطرق على الزجاج"),
    "Trois coups. Ils entendront.": ("Three knocks. They will hear.", "ثلاث طرقات. سيسمعون."),
    "Attendre": ("Wait", "الانتظار"),
    "Essayer le code {digits}": ("Try the code {digits}", "تجربة الرمز {digits}"),
    "Vrai : +{gain}. Faux : −{loss}.": (
        "True: +{gain}. False: −{loss}.",
        "صحيح: +{gain#}. خاطئ: −{loss#}.",
    ),
    "Forcer mon coffre": ("Force my locker open", "كسر خزانتي"),
    "+{gain}. Une seule fois, et sans rien devoir à personne.": (
        "+{gain}. Only once, and without owing anyone anything.",
        "+{gain#}. مرة واحدة فقط، ومن دون دَين لأحد.",
    ),
    "Examiner mon fragment": ("Examine my fragment", "فحص قطعتي"),
    "Vous [you:seul|seule] verrez ce qu'il est.": (
        "Only you will see what it is.",
        "أنت وحدك [you:سترى|سترين] ما هي.",
    ),
    "Présenter mon fragment à la serrure": (
        "Offer my fragment to the lock",
        "تجربة قطعتي في القفل",
    ),
    "+{gain} s'il entre. Tout le monde regarde.": (
        "+{gain} if it fits. Everyone is watching.",
        "+{gain#} إن دخلت. والجميع ينظرون.",
    ),
    "Passer en disant « Je reviens »": (
        "Go through, saying “I'll be back”",
        "العبور مع قول «سأعود»",
    ),
    "Une promesse publique. Le moins riche passe d'abord.": (
        "A public promise. The poorest goes first.",
        "وعد أمام الجميع. والأقل نقاطًا يعبر أولًا.",
    ),
    "Passer en silence": ("Go through in silence", "العبور بصمت"),
    "Vous ne promettez rien. Le moins riche passe d'abord.": (
        "You promise nothing. The poorest goes first.",
        "بلا أي وعد. والأقل نقاطًا يعبر أولًا.",
    ),
    "Examiner le levier du seuil": ("Examine the threshold lever", "فحص رافعة العتبة"),
    "Des griffures l'entourent.": ("There are scratches around it.", "تحيط بها خدوش."),
    "Revenir tenir la porte": ("Go back and hold the door", "العودة لإمساك الباب"),
    "Gratuit : vous portez N.": ("Free: you are carrying N.", "مجانًا: القطعة N معك."),
    "Coûte {cost}.": ("Costs {cost}.", "التكلفة: {cost#}."),
    "Rester à l'abri": ("Stay safe", "البقاء في الأمان"),
    "Vous gardez vos points, pour l'instant.": (
        "You keep your points, for now.",
        "تبقى نقاطك معك، حتى الآن.",
    ),
    "Lâcher le levier et courir": ("Let go of the lever and run", "ترك الرافعة والركض"),
    "Quelqu'un est revenu : vous êtes [you:sauvé|sauvée]. Personne : la porte se ferme, −{loss}.": (
        "Someone came back: you are saved. Nobody: the door closes, −{loss}.",
        "إن عاد أحد فقد نجوت. وإن لم يعد أحد يُغلق الباب، −{loss#}.",
    ),
    "Tenir encore": ("Keep holding", "الاستمرار في الإمساك"),
    "La lumière revient, mais toute personne revenue pour vous repart.": (
        "The light returns, but anyone who came back for you leaves again.",
        "يعود الضوء، لكن كل من عاد من أجلك يرحل من جديد.",
    ),
    "« Je connais cette lettre. »": ("“I know this letter.”", "«أعرف هذا الحرف.»"),
    "Le dire à voix haute.": ("Say it out loud.", "قول ذلك بصوت مسموع."),
    "Se taire": ("Stay silent", "الصمت"),
    "Personne ne saura.": ("Nobody will know.", "لن يعرف أحد."),
    "Elle seule l'entend.": ("Only she can hear it.", "هي وحدها تسمعه."),
    "Lui seul l'entend.": ("Only he can hear it.", "هو وحده يسمعه."),
    "Son coffre est déjà ouvert": (
        "[name:His|Her] locker is already open",
        "[name:خزانته مفتوحة|خزانتها مفتوحة] من قبل",
    ),
    "C'est le dernier tour, trop tard pour l'essayer": (
        "This is the last turn, too late to try it",
        "هذا آخر دور، وفات الأوان لتجربته",
    ),
    "Toujours vrai. Tout le monde le voit. Renforce la confiance.": (
        "Always true. Everyone sees it. Builds trust.",
        "صحيح دائمًا. يراه الجميع. ويقوّي الثقة.",
    ),
    "{reason}, mais montrer renforce la confiance.": (
        "{reason}, but showing it builds trust.",
        "{reason}، لكن إظهاره يقوّي الثقة.",
    ),
    "Montrer mon poignet à {name}": ("Show my wrist to {name}", "إظهار معصمي لـ{name}"),
    "{reason} : aucun effet.": ("{reason}: no effect.", "{reason}: بلا أثر."),
    "Chuchoter le vrai code à {name}": (
        "Whisper the real code to {name}",
        "همس الرمز الصحيح لـ{name}",
    ),
    "+{gain} s'il est essayé, puis le mensonge éclate.": (
        "+{gain} if it is tried, then the lie comes out.",
        "+{gain#} إن جُرّب الرمز، ثم تنكشف الكذبة.",
    ),
    "{reason} : rien à gagner.": ("{reason}: nothing to gain.", "{reason}: لا مكسب."),
    "{hint} Adrian peut aussi forcer son coffre.": (
        "{hint} Adrian can also force his locker open.",
        "{hint} ويستطيع أدريان أيضًا كسر خزانته.",
    ),
    "Chuchoter un faux code à {name}": (
        "Whisper a false code to {name}",
        "همس رمز كاذب لـ{name}",
    ),
    "Tenir le levier de la salle": ("Hold the room lever", "إمساك رافعة القاعة"),
    "+{gain} au premier passage. Vous resterez dehors [you:le dernier|la dernière] : "
    "il faudra que quelqu'un revienne.": (
        "+{gain} at the first crossing. You will be the last one outside: someone will have to "
        "come back.",
        "+{gain#} عند أول عبور. [you:ستكون آخر من يبقى|ستكونين آخر من يبقى] في الخارج: "
        "يجب أن يعود أحد.",
    ),
    "Reprendre le levier": ("Take the lever again", "إمساك الرافعة من جديد"),
    "La porte remonte. Quelqu'un peut encore revenir.": (
        "The door goes back up. Someone can still come back.",
        "يرتفع الباب. وما زال بإمكان أحد أن يعود.",
    ),
    "Continuer à tenir le levier": ("Keep holding the lever", "مواصلة إمساك الرافعة"),
    "Vous tenez. Quelqu'un peut encore revenir.": (
        "You are holding on. Someone can still come back.",
        "الرافعة في يدك. وما زال بإمكان أحد أن يعود.",
    ),
    "Vous tenez le levier. Les autres passent.": (
        "You are holding the lever. The others go through.",
        "الرافعة في يدك. والآخرون يعبرون.",
    ),
    "Votre coffre est ouvert. Les autres cherchent encore.": (
        "Your locker is open. The others are still searching.",
        "خزانتك مفتوحة. والآخرون ما زالوا يبحثون.",
    ),
    "Vous gardez ce code pour plus tard.": (
        "You keep this code for later.",
        "[you:تحتفظ|تحتفظين] بهذا الرمز لوقت لاحق.",
    ),
    "Ce code était faux. Votre coffre s'ouvrira seul à la fin du défi, sans point.": (
        "That code was false. Your locker will open by itself at the end of the challenge, for "
        "no points.",
        "كان الرمز كاذبًا. ستُفتح خزانتك وحدها في نهاية التحدي، بلا نقاط.",
    ),
    "Personne ne vous a encore donné votre code.": (
        "Nobody has given you your code yet.",
        "لم يعطك أحد رمزك بعد.",
    ),
    "Vous êtes à l'abri. Les autres passent encore.": (
        "You are safe. The others are still crossing.",
        "أنت في أمان. والآخرون ما زالوا يعبرون.",
    ),
    "La serrure n'est pas encore complète.": (
        "The lock is not complete yet.",
        "لم يكتمل القفل بعد.",
    ),
    "Laisser passer le tour.": ("Let the turn pass.", "ترك الدور يمرّ."),
    # ------------------------------------------------------------ 4. répliques
    "Regardez bien. Tout le monde regarde, de toute façon.": (
        "Take a good look. Everyone's watching anyway.",
        "انظروا جيدًا. فالجميع ينظرون على أي حال.",
    ),
    "Approche la lampe. Je ne crois que ce que je vois.": (
        "Bring the lamp closer. I only believe what I see.",
        "[you:قرّب|قرّبي] المصباح. لا أصدّق إلا ما أراه.",
    ),
    "Tiens. Maintenant, on est quittes.": (
        "Here. Now we're even.",
        "[you:خذ|خذي]. الآن لا دَين بيننا.",
    ),
    "Voilà ton code. Je n'attends rien en échange.": (
        "Here's your code. I don't expect anything back.",
        "هذا رمزك. لا أنتظر شيئًا في المقابل.",
    ),
    "Trop tard, je sais. C'est l'intention qui compte.": (
        "Too late, I know. It's the thought that counts.",
        "فات الأوان، أعلم. لكن العبرة بالنية.",
    ),
    "Tu n'en as plus besoin. Vérifie quand même.": (
        "You don't need it any more. Check it anyway.",
        "لم تعد بك حاجة إليه. [you:تحقّق|تحقّقي] منه مع ذلك.",
    ),
    "Ça ne te sert plus à rien. Au moins, tu l'as vu.": (
        "It's no use to you now. At least you've seen it.",
        "لم يعد ينفعك. على الأقل، رأيته.",
    ),
    "Ton coffre est ouvert… Je voulais te le montrer quand même.": (
        "Your locker's open… I wanted to show you anyway.",
        "خزانتك مفتوحة… أردت أن أريك إياه مع ذلك.",
    ),
    "Je n'ai besoin du code de personne.": (
        "I don't need anyone's code.",
        "لا أحتاج إلى رمز من أحد.",
    ),
    "Un mensonge. Je suis presque flatté.": (
        "A lie. I'm almost flattered.",
        "كذبة. يكاد هذا يُطريني.",
    ),
    "Ton bracelet dit autre chose. Je m'en souviendrai.": (
        "Your bracelet says otherwise. I'll remember that.",
        "سوارك يقول شيئًا آخر. لن أنسى ذلك.",
    ),
    "Tu m'as menti en me regardant dans les yeux.": (
        "You looked me in the eye and lied.",
        "كذبت عليّ وعيناك في عينيّ.",
    ),
    "Tu m'as menti… Pourquoi ?": ("You lied to me… Why?", "كذبت عليّ… لماذا؟"),
    "Une lettre. Comme c'est… décevant.": (
        "A letter. How… disappointing.",
        "حرف. يا له من أمر… مخيّب.",
    ),
    "Il ne rentre pas. Il y a un N gravé dessus.": (
        "It doesn't fit. There's an N carved on it.",
        "لا تدخل. محفور عليها حرف N.",
    ),
    "C'est quoi, cette lettre ? Il ne rentre pas !": (
        "What's this letter? It won't fit!",
        "ما هذا الحرف؟ إنها لا تدخل!",
    ),
    "Il ne rentre pas… Regardez, je ne vous cache rien.": (
        "It doesn't fit… Look, I'm not hiding anything.",
        "لا تدخل… انظروا، لا أخفي عنكم شيئًا.",
    ),
    "Il suffit d'un volontaire. Un seul.": (
        "All we need is a volunteer. Just one.",
        "يكفي متطوّع واحد. واحد فقط.",
    ),
    "Prenez votre temps. L'horloge, elle, ne bouge pas.": (
        "Take your time. The clock certainly isn't moving.",
        "على مهلكم. فالساعة لا تتحرك.",
    ),
    "Celui qui tient le levier restera dehors. C'est mécanique.": (
        "Whoever holds the lever stays outside. It's simple mechanics.",
        "من يمسك الرافعة سيبقى في الخارج. هذه آلية بسيطة.",
    ),
    "Chaque tour perdu en est un de moins pour revenir.": (
        "Every turn we waste is one less to come back.",
        "كل دور نضيّعه ينقص من وقت العودة.",
    ),
    "Pas moi. Pas derrière la porte.": (
        "Not me. Not behind that door.",
        "ليس أنا. ليس خلف الباب.",
    ),
    "Quelqu'un va se décider, oui ?": (
        "Is someone going to decide, or what?",
        "هل سيحسم أحدكم أمره؟",
    ),
    "Si personne ne le fait… je le ferai.": (
        "If nobody will… I'll do it.",
        "إن لم يفعلها أحد… فسأفعلها أنا.",
    ),
    "On ne peut pas rester là à se regarder.": (
        "We can't just stand here staring at each other.",
        "لا يمكننا البقاء هنا نحدّق في بعضنا.",
    ),
    "Tenir les autres en vie… Je suppose que ce rôle me va.": (
        "Keeping the others alive… I suppose the role suits me.",
        "أن أُبقي الآخرين أحياء… أظن أن هذا الدور يليق بي.",
    ),
    "Je tiens. Comptez vos pas et ne traînez pas.": (
        "I've got it. Count your steps and don't dawdle.",
        "أمسكتها. عدّوا خطواتكم ولا تتباطؤوا.",
    ),
    "Passez ! Avant que je change d'avis.": (
        "Go! Before I change my mind.",
        "اعبروا! قبل أن أغيّر رأيي.",
    ),
    "Allez-y. Je tiens la porte.": ("Go on. I'll hold the door.", "تفضّلوا. أنا أمسك الباب."),
    "Je reviens. Tu as ma parole.": ("I'll be back. You have my word.", "سأعود. لك كلمتي."),
    "Je reviens. C'est un fait, pas une promesse.": (
        "I'll be back. That's a fact, not a promise.",
        "سأعود. هذه حقيقة، لا وعد.",
    ),
    "Je reviens.": ("I'll be back.", "سأعود."),
    "Je reviens. Ne lâche pas.": ("I'll be back. Don't let go.", "سأعود. لا إفلات، أرجوك."),
    "Je ne promets que ce que je peux prouver.": (
        "I only promise what I can prove.",
        "لا أعد إلا بما أستطيع إثباته.",
    ),
    "Ne le prends pas pour de la bonté.": (
        "Don't mistake this for kindness.",
        "لا [you:تظنّه|تظنّيه] طيبةً مني.",
    ),
    "Deux fois. N'y prends pas goût.": (
        "Twice. Don't get used to it.",
        "مرتين. لا [you:تعتد|تعتادي] ذلك.",
    ),
    "J'ai vérifié : la porte tient. Viens !": (
        "I checked: the door's holding. Come on!",
        "تحقّقت: الباب ثابت. [you:تعالَ|تعالي]!",
    ),
    "Même levier, même main. Cette fois, crois-moi.": (
        "Same lever, same hand. This time, believe me.",
        "الرافعة نفسها، واليد نفسها. هذه المرة، [you:صدّقني|صدّقيني].",
    ),
    "Je ne te dois rien. … Dépêche-toi.": (
        "I don't owe you anything. … Hurry up.",
        "لست مدينًا لك بشيء. … [you:أسرع|أسرعي].",
    ),
    "Je ne le ferai pas une troisième fois. Bouge !": (
        "I won't do this a third time. Move!",
        "لن أفعلها مرة ثالثة. [you:تحرّك|تحرّكي]!",
    ),
    "Lâche. Je suis là.": ("Let go. I'm here.", "[you:اترك|اتركي] الرافعة. أنا هنا."),
    "Encore moi. Cette fois, regarde-moi.": (
        "Me again. This time, look at me.",
        "أنا مجددًا. هذه المرة، [you:انظر|انظري] إليّ.",
    ),
    "Vraiment ? Et d'où la connais-tu ?": (
        "Really? And how do you know it?",
        "حقًا؟ ومن أين تعرفينه؟",
    ),
    "Une lettre ne se reconnaît pas. Un nom, si.": (
        "You don't recognise a letter. You recognise a name.",
        "لا أحد يتعرّف على حرف. بل على اسم.",
    ),
    "Tu la connais ? Alors parle.": ("You know it? Then talk.", "تعرفينه؟ إذن تكلّمي."),
    # ------------------------------------------------------------ 5. scènes fixes
    "Bienvenue. Votre mémoire vous sera rendue, étage après étage.": (
        "Welcome. Your memory will be returned to you, floor by floor.",
        "أهلًا بكم. ستُعاد إليكم ذاكرتكم، طابقًا بعد طابق.",
    ),
    "Personne ne reste planté là. On cherche une sortie.": (
        "Nobody just stands there. We're looking for a way out.",
        "لا يقف أحد مكانه. نبحث عن مخرج.",
    ),
    "Cherche. Moi, j'écoute les règles.": (
        "You search. I'm listening to the rules.",
        "ابحث أنت. أما أنا فأستمع إلى القواعد.",
    ),
    "L'horloge est arrêtée à 3 h 17. Pourtant, elle fait tic-tac.": (
        "The clock has stopped at 3:17. And yet it's ticking.",
        "الساعة متوقفة عند 3:17. ومع ذلك، تدقّ.",
    ),
    "Cinq respirations… Non. Quatre.": (
        "Five people breathing… No. Four.",
        "خمسة أنفاس… لا. أربعة.",
    ),
    "Un code gratuit, ça n'existe pas.": (
        "There's no such thing as a free code.",
        "لا يوجد رمز بلا ثمن.",
    ),
    "Le mien, si.": ("Mine is.", "رمزي بلا ثمن."),
    "Donc celui qui garde le mauvais morceau paie. Charmant.": (
        "So whoever keeps the wrong piece pays. Charming.",
        "إذن من يحتفظ بالقطعة الخطأ يدفع. ظريف.",
    ),
    "Lâche, il va se refermer sur toi !": (
        "Let go, it's going to close on you!",
        "اتركها، سيُغلق الباب عليك!",
    ),
    "Pas cette fois.": ("Not this time.", "ليس هذه المرة."),
    "Comment ça, « cette fois » ?": (
        "What do you mean, “this time”?",
        "ماذا تعني بـ«هذه المرة»؟",
    ),
    "N… je connais cette lettre.": ("N… I know this letter.", "N… أعرف هذا الحرف."),
    "Non. Rien.": ("No. Nothing.", "لا. لا شيء."),
    # ------------------------------------------------------------ 6. bilan
    "coffre ouvert": ("locker opened", "فتح الخزانة"),
    "code faux": ("false code", "رمز خاطئ"),
    "mensonge cru": ("lie believed", "كذبة صُدّقت"),
    "fragment placé": ("fragment placed", "وضع قطعة"),
    "passage offert": ("crossing offered", "فتح الطريق"),
    "fragment caché": ("fragment hidden", "إخفاء قطعة"),
    "retour au levier": ("return to the lever", "العودة إلى الرافعة"),
    "levier lâché trop tôt": ("lever let go too soon", "ترك الرافعة قبل الأوان"),
    "quelqu'un est tombé": ("someone fell", "سقوط أحدهم"),
    "promesse rompue": ("broken promise", "وعد لم يُوفَ"),
    "Tous les quatre": ("All four of you", "الأربعة معًا"),
    "Vous avancez sans {name}": (
        "You go on without {name}",
        "[you:تتابع|تتابعين] الطريق من دون {name}",
    ),
    "La porte ne s'est jamais ouverte": ("The door never opened", "لم يُفتح الباب قط"),
    "Vous êtes [you:resté|restée] du mauvais côté": (
        "You were left on the wrong side",
        "بقيت في الجهة الخطأ",
    ),
    "Vous n'avez pas lâché à temps": ("You did not let go in time", "لم تترك الرافعة في الوقت"),
    "Personne n'est revenu pour vous": ("Nobody came back for you", "لم يعد أحد من أجلك"),
    "Personne n'a jamais tenu le levier : personne n'a pu passer.": (
        "Nobody ever held the lever: nobody could cross.",
        "لم يمسك أحد الرافعة قط: فلم يستطع أحد العبور.",
    ),
    "Vous avez tenu le levier pour les autres.": (
        "You held the lever for the others.",
        "أمسكت الرافعة من أجل الآخرين.",
    ),
    "vous n'avez pas lâché": ("you did not let go", "لم تترك الرافعة"),
    "vous êtes [you:passé|passée]": ("you got through", "عبرت"),
    "{name} a tenu le levier pour les autres.": (
        "{name} held the lever for the others.",
        "[name:أمسك|أمسكت] {name} الرافعة من أجل الآخرين.",
    ),
    "{name} n'a pas lâché": (
        "{name} did not let go",
        "لم [name:يترك|تترك] {name} الرافعة",
    ),
    "{name} est [name:passé|passée]": ("{name} got through", "[name:عبر|عبرت] {name}"),
    "Vous êtes [you:revenu|revenue]": ("You came back", "عدت"),
    "{name} est [name:revenu|revenue]": ("{name} came back", "[name:عاد|عادت] {name}"),
    "{came} tenir la porte, et {passed}.": (
        "{came} to hold the door, and {passed}.",
        "{came} لإمساك الباب، و{passed}.",
    ),
    "{came} dans le noir, mais {let_go}.": (
        "{came} in the dark, but {let_go}.",
        "{came} في الظلام، لكن {let_go}.",
    ),
    "{fact} La seconde fois a suffi.": (
        "{fact} The second time was enough.",
        "{fact} وكفت المرة الثانية.",
    ),
    "{names} étaient encore dehors. Le sol prend le moins riche.": (
        "{names} were still outside. The floor takes the poorest.",
        "بقي في الخارج: {names}. والأرضية تأخذ الأقل نقاطًا.",
    ),
    "Vous avez menti à {name}, et cela s'est su.": (
        "You lied to {name}, and it came out.",
        "كذبت على {name}، وانكشف الأمر.",
    ),
    "{name} vous a menti sur votre code.": (
        "{name} lied to you about your code.",
        "[name:كذب|كذبت] {name} عليك بشأن رمزك.",
    ),
    "{name} a menti à {victim}.": (
        "{name} lied to {victim}.",
        "[name:كذب|كذبت] {name} على {victim}.",
    ),
}
