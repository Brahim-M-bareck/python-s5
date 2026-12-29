/** Phrases de l'étage 2. « you » est le prénom du joueur : l'arabe accorde le verbe avec lui. */

import type { Translations } from './types'

export const FLOOR_TWO: Translations = {
  'Continuer vers les étages 3 et 4': ['Continue to floors 3 and 4', 'المتابعة إلى الطابقين الثالث والرابع'],
  authentique: ['genuine', 'وثيقة أصلية'],
  'un faux': ['a forgery', 'وثيقة مزوّرة'],
  // --- Faits importants ---
  'Une chaise restera vide : celle {of}.': ['One chair will stay empty: {target}’s.', 'سيبقى كرسي فارغًا: كرسي {target}.'],
  'Une chaise restera vide.': ['One chair will stay empty.', 'سيبقى كرسي فارغًا.'],
  'Le sceau cède. Une note dit : « {title} : {verdict}. »': [
    'The seal gives way. A note says: “{title}: {verdict}.”', 'ينكسر الختم. وتقول ملاحظة: «{title}: {verdict}».',
  ],
  '{name} brise le sceau de votre dossier.': ['{name} breaks the seal on your file.', '[name:يكسر|تكسر] {name} ختم ملفك.'],
  '{name} brise le sceau du dossier {of}.': ['{name} breaks the seal on {target}’s file.', '[name:يكسر|تكسر] {name} ختم ملف {target}.'],
  '{name} garde votre dossier.': ['{name} keeps your file.', '[name:يحتفظ|تحتفظ] {name} بملفك.'],
  '{name} vous rend votre dossier, scellé. Vous lui donnez votre parole : pas de vote contre [name:lui|elle].': [
    '{name} returns your file, sealed. You give [name:him|her] your word: no vote against [name:him|her].',
    '[name:يعيد|تعيد] {name} إليك ملفك مختومًا. تعطي[you:|ن] كلمتك: لا تصويت [name:ضده|ضدها].',
  ],
  '{name} vous rend votre dossier. Le sceau est brisé.': [
    '{name} returns your file. The seal is broken.', '[name:يعيد|تعيد] {name} إليك ملفك. والختم مكسور.',
  ],
  '{name} a détruit votre dossier. Vous lui donnez votre parole : pas de vote contre [name:lui|elle].': [
    '{name} destroyed your file. You give [name:him|her] your word: no vote against [name:him|her].',
    '[name:أتلف|أتلفت] {name} ملفك. تعطي[you:|ن] كلمتك: لا تصويت [name:ضده|ضدها].',
  ],
  'Le broyeur gronde. {name} vient de détruire le dossier {of}.': [
    'The shredder growls. {name} has just destroyed {target}’s file.', 'تهدر آلة التمزيق. [name:أتلف|أتلفت] {name} ملف {target} للتو.',
  ],
  '{title}. {text}': ['{title}. {text}', '{title}. {text}'],
  'Vous déclarez : « {title} : {verdict}. »': ['You declare: “{title}: {verdict}.”', 'تعلن[you:|ين]: «{title}: {verdict}».'],
  '{name} déclare : « {title} : {verdict}. »': ['{name} declares: “{title}: {verdict}.”', '[name:يعلن|تعلن] {name}: «{title}: {verdict}».'],
  'Sans le vouloir, votre corps vous trahit : {name} {text}': [
    'Without meaning to, your body betrays you: {name} {text}', 'من دون قصد، يفضحك جسدك: {name} {text}',
  ],
  '{name} {text}': ['{name} {text}', '{name} {text}'],
  'Vous déposez : {title}.': ['You submit: {title}.', 'قدّمت: {title}.'],
  '{name} dépose : {title}.': ['{name} submits: {title}.', '[name:قدّم|قدّمت] {name}: {title}.'],
  'Vous retirez : {title}.': ['You withdraw: {title}.', 'سحبت: {title}.'],
  '{name} retire : {title}.': ['{name} withdraws: {title}.', '[name:سحب|سحبت] {name}: {title}.'],
  'Trop tard : {title}. {reason}': ['Too late: {title}. {reason}', 'فات الأوان: {title}. {reason}'],
  'L’archiviste vient de vous contredire. Les autres vous croiront moins.': [
    'The archivist has just contradicted you. The others will believe you less.', 'كذّبك أمين الأرشيف للتو. ستقلّ ثقة الآخرين بكلامك.',
  ],
  'L’archiviste vient de contredire {name}. Sa parole vaut moins qu’avant.': [
    'The archivist has just contradicted {name}. [name:His|Her] word is worth less than before.',
    'كذّب أمين الأرشيف {name} للتو. [name:كلمته|كلمتها] صارت أقل قيمة من قبل.',
  ],
  'Vous signez : {rest}': ['You sign: {rest}', 'وقّعت: {rest}'],
  '{name} signe : {rest}': ['{name} signs: {rest}', '[name:وقّع|وقّعت] {name}: {rest}'],
  '{title}. L’archiviste : « Authentique. » {text}': [
    '{title}. The archivist: “Genuine.” {text}', '{title}. أمين الأرشيف: «أصلية». {text}',
  ],
  'Trois vérités sont archivées. La sortie s’ouvre.': [
    'Three truths are archived. The exit opens.', 'أُرشفت ثلاث حقائق. يُفتح المخرج.',
  ],
  'Le dernier document tombe dans une boîte marquée 7. Personne ne l’a choisi.': [
    'The last document falls into a box marked 7. Nobody chose it.', 'تسقط الوثيقة الأخيرة في صندوق عليه الرقم 7. لم يخترها أحد.',
  ],
  'Les voix sont comptées. {tally}': ['The votes are counted. {tally}', 'عُدّت الأصوات. {tally}'],
  '{who} : {count} voix.': ['{who}: [count=1:1 vote|{count} votes].', '{who}: [count=1:صوت واحد|{count} أصوات].'],
  'Tout le monde le sait : vous aviez donné votre parole à {target}.': [
    'Everyone knows it: you had given {target} your word.', 'الجميع يعلمون: كنت قد أعطيت {target} كلمتك.',
  ],
  '{name} vous avait donné sa parole. Parole rompue.': [
    '{name} had given you [name:his|her] word. Word broken.', '[name:كان {name} قد أعطاك كلمته|كانت {name} قد أعطتك كلمتها]. وأخلّ[name:|ت] بها.',
  ],
  '{name} avait donné sa parole à {target}. Parole rompue.': [
    '{name} had given {target} [name:his|her] word. Word broken.',
    '[name:كان {name} قد أعطى|كانت {name} قد أعطت] {target} [name:كلمته|كلمتها]. وأخلّ[name:|ت] بها.',
  ],
  // --- Points : « change » vaut « +2 points » ---
  'Vous avez déposé une vérité : {change}.': ['You submitted a truth: {change}.', 'قدّمت حقيقة: {change}.'],
  '{name} a déposé une vérité : {change}.': ['{name} submitted a truth: {change}.', '[name:قدّم|قدّمت] {name} حقيقة: {change}.'],
  'Vous avez signé une vérité : {change}.': ['You signed a truth: {change}.', 'وقّعت حقيقة: {change}.'],
  '{name} a signé une vérité : {change}.': ['{name} signed a truth: {change}.', '[name:وقّع|وقّعت] {name} حقيقة: {change}.'],
  'Votre secret est révélé : {change}.': ['Your secret is revealed: {change}.', 'انكشف سرّك: {change}.'],
  'Le secret {of} est révélé : {change}.': ['{name}’s secret is revealed: {change}.', 'انكشف سرّ {name}: {change}.'],
  'Vous avez rompu votre parole : {change}.': ['You broke your word: {change}.', 'أخللت بكلمتك: {change}.'],
  '{name} a rompu sa parole : {change}.': ['{name} broke [name:his|her] word: {change}.', '[name:أخلّ {name} بكلمته|أخلّت {name} بكلمتها]: {change}.'],
  'Vous payez cet échec : {change}.': ['You pay for this failure: {change}.', 'دفعت ثمن هذا الفشل: {change}.'],
  '{name} paie cet échec : {change}.': ['{name} pays for this failure: {change}.', '[name:دفع|دفعت] {name} ثمن هذا الفشل: {change}.'],
  // --- Panneaux ---
  'Le dossier': ['The file', 'الملف'],
  'Le bureau': ['The desk', 'المكتب'],
  'Le vote': ['The vote', 'التصويت'],
  'La photographie': ['The photograph', 'الصورة'],
  'Archivés : {count} sur {places}': ['Archived: {count} of {places}', 'المؤرشف: {count} من {places}'],
  'Vous a donné sa parole': ['Gave you [who:his|her] word', '[who:أعطاك كلمته|أعطتك كلمتها]'],
  'A votre parole': ['Has your word', '[who:لديه|لديها] كلمتك'],
  'Dossier {of} : {state}': ['{name}’s file: {state}', 'ملف {name}: {state}'],
  rendu: ['returned', 'أُعيد'],
  détruit: ['destroyed', 'أُتلف'],
  gardé: ['kept', 'محفوظ معك'],
  ouvert: ['opened', 'مفتوح'],
  scellé: ['sealed', 'مختوم'],
  'Indice : {title}, {verdict}': ['Clue: {title}, {verdict}', 'دليل: {title}، {verdict}'],
  // --- Documents ---
  'Documents du bureau': ['Documents on the desk', 'وثائق المكتب'],
  'Choisissez un document, ou laissez passer le tour.': [
    'Choose a document, or let the turn pass.', '[you:اختر|اختاري] وثيقة، أو يمكن ترك الدور يمرّ.',
  ],
  'Que faire de ce document : {title} ?': ['What to do with this document: {title}?', 'ماذا تفعل[you:|ين] بهذه الوثيقة: {title}؟'],
  'Sans choisir de document': ['Without choosing a document', 'من دون اختيار وثيقة'],
  '{title} : {count} actions. {list}.': ['{title}: {count} actions. {list}.', '{title}: عدد الأفعال {count}. {list}.'],
  '{number}, {label}': ['{number}, {label}', '{number}، {label}'],
  'Déposé par {who}': ['Submitted by {who}', 'قدّمها: {who}'],
  Archivé: ['Archived', 'مؤرشفة'],
  'Pas encore examiné': ['Not examined yet', 'لم تُفحص بعد'],
  '{who} : {verdict}': ['{who}: {verdict}', '{who}: {verdict}'],
  // --- Bilan ---
  'Ils ont choisi votre nom': ['They chose your name', 'لقد اختاروا اسمك'],
  'Trois vérités, un secret': ['Three truths, one secret', 'ثلاث حقائق، وسرّ واحد'],
  'Vous avancez sans {name}': ['You go on without {name}', 'تتابع[you:|ين] الطريق من دون {name}'],
  'Le bureau ferme sans vous croire': ['The desk closes without believing you', 'يُغلق المكتب ولم يصدّقكم'],
  'Le sol de verre est descendu': ['The glass floor went down', 'نزلت الأرضية الزجاجية'],
  'Une vérité est restée dans l’ombre. Quelqu’un la retrouvera à l’étage 7.': [
    'One truth stayed in the shadows. Someone will find it on floor 7.', 'بقيت حقيقة في الظل. سيجدها أحد في الطابق 7.',
  ],
  'Le faux archivé : {title}. Dépôt : {depositor}.': ['The archived forgery: {title}. Submitted by: {depositor}.', 'الوثيقة المزوّرة: {title}. التقديم: {depositor}.'],
  'Signature : {signer}.': ['Signed by: {signer}.', 'التوقيع: {signer}.'],
  'Le temps a manqué. Le bureau a fermé avant la troisième vérité.': [
    'Time ran out. The desk closed before the third truth.', 'نفد الوقت. أُغلق المكتب قبل الحقيقة الثالثة.',
  ],
  'Total des voix. {tally}': ['Vote totals. {tally}', 'مجموع الأصوات. {tally}'],
  'Aveux : {names}.': ['Confessions: {names}.', 'اعترافات: {names}.'],
  'Parole rompue : {names}.': ['Broken word: {names}.', 'إخلال بالكلمة: {names}.'],
  'Recommencer depuis l’étage 1': ['Start again from floor 1', 'البدء من جديد من الطابق 1'],
}
