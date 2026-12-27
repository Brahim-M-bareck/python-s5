/** Phrases de l'étage 1. « you » est le prénom du joueur : l'arabe accorde le verbe avec lui. */

import type { Translations } from './types'

export const FLOOR_ONE: Translations = {
  // --- Faits importants ---
  'La lettre N s’allume dans le levier du seuil, puis dans le bois du cinquième lit.': [
    'The letter N lights up in the threshold lever, then in the wood of the fifth bed.',
    'يضيء الحرف N في رافعة العتبة، ثم في خشب السرير الخامس.',
  ],
  '{name} vous chuchote un code. Votre coffre est déjà ouvert : il ne sert plus.': [
    '{name} whispers a code to you. Your locker is already open: it is no use now.',
    '[name:يهمس|تهمس] {name} لك برمز. خزانتك مفتوحة من قبل: لم يعد ينفع.',
  ],
  '{name} vous chuchote un code : {digits}. Vrai ou faux, [name:lui seul|elle seule] le sait.': [
    '{name} whispers a code to you: {digits}. True or false, only [name:he|she] knows.',
    '[name:يهمس|تهمس] {name} لك برمز: {digits}. صحيح أم كاذب؟ [name:هو وحده يعرف|هي وحدها تعرف].',
  ],
  '{name} vous montre votre code : {digits}. Vous pourrez l’essayer au prochain tour.': [
    '{name} shows you your code: {digits}. You can try it next turn.',
    '[name:يُريك|تُريك] {name} رمزك: {digits}. يمكنك تجربته في الدور القادم.',
  ],
  'Votre fragment porte une lettre : N. Il n’a pas la forme de la serrure.': [
    'Your fragment bears a letter: N. It is not the shape of the lock.', 'على قطعتك حرف: N. شكلها لا يناسب القفل.',
  ],
  'Votre fragment a la forme de la serrure.': ['Your fragment is the shape of the lock.', 'شكل قطعتك يناسب القفل.'],
  'La serrure se complète seule. Vous cachiez un fragment.': [
    'The lock completes itself. You were hiding a fragment.', 'يكتمل القفل وحده. كنت تُخفي[you:|ن] قطعة.',
  ],
  'La serrure est complète. Au prochain tour, la porte pourra s’ouvrir.': [
    'The lock is complete. Next turn, the door can open.', 'اكتمل القفل. في الدور القادم، يمكن أن يُفتح الباب.',
  ],
  'Vous restez : personne ne tient encore le levier.': [
    'You stay: nobody is holding the lever yet.', '[you:تبقى|تبقين] في مكانك: لا أحد يمسك الرافعة بعد.',
  ],
  'Un seul passe par tour. À égalité de points, le sort a choisi {target}.': [
    'Only one person passes per turn. Points were tied, and chance chose {target}.',
    'يعبر شخص واحد في كل دور. تساوت النقاط، فاختارت القرعة {target}.',
  ],
  'Un seul passe par tour. {target} a moins de points que vous et passe d’abord.': [
    'Only one person passes per turn. {target} has fewer points than you and goes first.',
    'يعبر شخص واحد في كل دور. نقاط {target} أقل من نقاطك، [target:فيعبر|فتعبر] أولًا.',
  ],
  'Une seule main suffit. À égalité de points, le sort a choisi {target}.': [
    'One hand is enough. Points were tied, and chance chose {target}.', 'تكفي يد واحدة. تساوت النقاط، فاختارت القرعة {target}.',
  ],
  'Une seule main suffit. {target} a moins de points que vous et tient le levier.': [
    'One hand is enough. {target} has fewer points than you and holds the lever.',
    'تكفي يد واحدة. نقاط {target} أقل من نقاطك، [target:فيمسك|فتمسك] الرافعة.',
  ],
  'La lanterne s’éteint. Des pas, derrière la porte. Est-ce que quelqu’un revient ?': [
    'The lantern goes out. Footsteps, behind the door. Is someone coming back?', 'ينطفئ الفانوس. خطوات خلف الباب. هل يعود أحد؟',
  ],
  'La lanterne s’éteint. {name} tient encore la porte, sans rien voir.': [
    'The lantern goes out. {name} is still holding the door, unable to see a thing.',
    'ينطفئ الفانوس. ما [name:زال|زالت] {name} [name:يمسك|تمسك] الباب، ولا [name:يرى|ترى] شيئًا.',
  ],
  'Personne n’était là. La porte se referme.': ['Nobody was there. The door closes.', 'لم يكن هناك أحد. يُغلق الباب.'],
  '{name} a lâché. Personne n’était là pour retenir la porte.': [
    '{name} let go. Nobody was there to hold the door.', '[name:ترك|تركت] {name} الرافعة. ولم يكن هناك أحد ليمسك الباب.',
  ],
  'La lumière revient. Personne n’était là. Vous tenez toujours.': [
    'The light returns. Nobody was there. You are still holding on.', 'يعود الضوء. لم يكن هناك أحد. وما زالت الرافعة في يدك.',
  ],
  'La lumière revient. {name} n’a pas lâché, et personne n’était là.': [
    'The light returns. {name} did not let go, and nobody was there.',
    'يعود الضوء. لم [name:يترك|تترك] {name} الرافعة، ولم يكن هناك أحد.',
  ],
  '{target} n’a pas lâché. Votre main est restée vide : vous reculez.': [
    '{target} did not let go. Your hand stayed empty: you step back.',
    'لم [target:يترك|تترك] {target} الرافعة. بقيت يدك فارغة: تتراجع[you:|ين].',
  ],
  '{name} était là pour vous. Vous n’avez pas lâché : {name} repart.': [
    '{name} was there for you. You did not let go: {name} leaves again.',
    '[name:كان|كانت] {name} هناك من أجلك. لم تترك[you:|ي] الرافعة: [name:يرحل|ترحل] {name} من جديد.',
  ],
  '{name} était là. {target} n’a pas lâché : {name} repart.': [
    '{name} was there. {target} did not let go: {name} leaves again.',
    '[name:كان|كانت] {name} هناك. لم [target:يترك|تترك] {target} الرافعة: [name:يرحل|ترحل] {name} من جديد.',
  ],
  '{people} tenez le levier du seuil. {end}': ['{people} are holding the threshold lever. {end}', 'رافعة العتبة في يد: {people}. {end}'],
  '{people} tiennent le levier du seuil. {end}': ['{people} are holding the threshold lever. {end}', 'رافعة العتبة في يد: {people}. {end}'],
  '{people} tient le levier du seuil. {end}': ['{people} is holding the threshold lever. {end}', 'رافعة العتبة في يد {people}. {end}'],
  'Vous êtes [you:sauvé|sauvée].': ['You are saved.', 'لقد نجوت.'],
  '{name} est [name:sauvé|sauvée].': ['{name} is saved.', '[name:نجا|نجت] {name}.'],
  'Les tours sont finis. C’est le dernier appel.': ['The turns are over. This is the last call.', 'انتهت الأدوار. هذا هو النداء الأخير.'],
  '{name} frappe trois coups. Dernier appel : revenir, ou rester.': [
    '{name} knocks three times. Last call: go back, or stay.', '[name:يطرق|تطرق] {name} ثلاث طرقات. النداء الأخير: العودة أو البقاء.',
  ],
  // --- Points : « change » vaut « +2 points » ---
  'Vous ouvrez votre coffre : {change}.': ['You open your locker: {change}.', 'فتحت خزانتك: {change}.'],
  '{name} ouvre son coffre : {change}.': ['{name} opens [name:his|her] locker: {change}.', '[name:فتح {name} خزانته|فتحت {name} خزانتها]: {change}.'],
  'Vous essayez un code faux : {change}.': ['You try a false code: {change}.', 'جرّبت رمزًا كاذبًا: {change}.'],
  '{name} essaie un code faux : {change}.': ['{name} tries a false code: {change}.', '[name:جرّب|جرّبت] {name} رمزًا كاذبًا: {change}.'],
  'Votre mensonge a été cru : {change}.': ['Your lie was believed: {change}.', 'صُدّقت كذبتك: {change}.'],
  'Le mensonge {of} a été cru : {change}.': ['{name}’s lie was believed: {change}.', 'صُدّقت كذبة {name}: {change}.'],
  'Vous placez un fragment : {change}.': ['You place a fragment: {change}.', 'وضعت قطعة في القفل: {change}.'],
  '{name} place un fragment : {change}.': ['{name} places a fragment: {change}.', '[name:وضع|وضعت] {name} قطعة في القفل: {change}.'],
  'Vous offrez le premier passage : {change}.': ['You make the first crossing possible: {change}.', 'فتحت الطريق لأول عبور: {change}.'],
  '{name} offre le premier passage : {change}.': [
    '{name} makes the first crossing possible: {change}.', '[name:فتح|فتحت] {name} الطريق لأول عبور: {change}.',
  ],
  'Vous cachiez un fragment : {change}.': ['You were hiding a fragment: {change}.', 'أخفيت قطعة: {change}.'],
  '{name} cachait un fragment : {change}.': ['{name} was hiding a fragment: {change}.', '[name:أخفى|أخفت] {name} قطعة: {change}.'],
  'Vous payez votre retour : {change}.': ['You pay for your return: {change}.', 'دفعت ثمن عودتك: {change}.'],
  '{name} paie son retour : {change}.': ['{name} pays for [name:his|her] return: {change}.', '[name:دفع {name} ثمن عودته|دفعت {name} ثمن عودتها]: {change}.'],
  'Vous avez lâché pour rien : {change}.': ['You let go for nothing: {change}.', 'تركت الرافعة بلا جدوى: {change}.'],
  '{name} a lâché pour rien : {change}.': ['{name} let go for nothing: {change}.', '[name:ترك|تركت] {name} الرافعة بلا جدوى: {change}.'],
  'Vous laissez quelqu’un derrière vous : {change}.': ['You leave someone behind: {change}.', 'تركت أحدًا خلفك: {change}.'],
  '{name} laisse quelqu’un derrière : {change}.': ['{name} leaves someone behind: {change}.', '[name:ترك {name} أحدًا خلفه|تركت {name} أحدًا خلفها]: {change}.'],
  'Vous n’avez pas tenu parole : {change}.': ['You broke your word: {change}.', 'لم [you:تفِ|تفي] بوعدك: {change}.'],
  '{name} n’a pas tenu parole : {change}.': ['{name} broke [name:his|her] word: {change}.', 'لم [name:يفِ {name} بوعده|تفِ {name} بوعدها]: {change}.'],
  // --- Faits simples ---
  'Votre coffre s’ouvre seul, sans point. Il contient un fragment.': [
    'Your locker opens by itself, for no points. There is a fragment inside.', 'تُفتح خزانتك وحدها، بلا نقاط. وفيها قطعة.',
  ],
  'Le coffre {of} s’ouvre seul, sans point.': ['{name}’s locker opens by itself, for no points.', 'تُفتح خزانة {name} وحدها، بلا نقاط.'],
  '{name} chuchote quelque chose à {target}.': ['{name} whispers something to {target}.', '[name:يهمس|تهمس] {name} بشيء لـ{target}.'],
  '{name} vous montre votre code, mais votre coffre est déjà ouvert.': [
    '{name} shows you your code, but your locker is already open.', '[name:يُريك|تُريك] {name} رمزك، لكن خزانتك مفتوحة من قبل.',
  ],
  '{name} examine son fragment en silence.': [
    '{name} silently examines [name:his|her] fragment.', '[name:يفحص {name} قطعته|تفحص {name} قطعتها] بصمت.',
  ],
  '{name} se penche sur le levier du seuil.': ['{name} leans over the threshold lever.', '[name:ينحني|تنحني] {name} فوق رافعة العتبة.'],
  'Vous gardez le fragment refusé.': ['You keep the rejected fragment.', 'تبقى القطعة المرفوضة معك.'],
  '{name} garde le fragment refusé.': ['{name} keeps the rejected fragment.', '[name:يحتفظ|تحتفظ] {name} بالقطعة المرفوضة.'],
  'Vous passez sans rien promettre.': ['You go through, promising nothing.', 'عبرت من دون أي وعد.'],
  '{name} passe sans rien promettre.': ['{name} goes through, promising nothing.', '[name:يعبر|تعبر] {name} من دون أي وعد.'],
  'Vous reprenez le levier : la porte remonte.': ['You take the lever again: the door goes back up.', 'أمسكت الرافعة من جديد: يرتفع الباب.'],
  '{name} reprend le levier : la porte remonte.': [
    '{name} takes the lever again: the door goes back up.', '[name:يمسك|تمسك] {name} الرافعة من جديد: يرتفع الباب.',
  ],
  'Le fragment N entre dans le levier du seuil : votre retour est gratuit.': [
    'Fragment N fits into the threshold lever: your return is free.', 'تدخل القطعة N في رافعة العتبة: عودتك مجانية.',
  ],
  'Le fragment N entre dans le levier du seuil : son retour est gratuit.': [
    'Fragment N fits into the threshold lever: [name:his|her] return is free.', 'تدخل القطعة N في رافعة العتبة: [name:عودته|عودتها] مجانية.',
  ],
  'Vous restez à l’abri.': ['You stay safe.', 'بقيت في الأمان.'],
  '{name} reste à l’abri.': ['{name} stays safe.', '[name:يبقى|تبقى] {name} في الأمان.'],
  // --- Panneaux ---
  'Le poignet': ['The wrist', 'المعصم'],
  'La porte': ['The door', 'الباب'],
  'Le noir': ['The dark', 'الظلام'],
  'Dernier appel': ['Last call', 'النداء الأخير'],
  'La lettre': ['The letter', 'الحرف'],
  'Le palier': ['The landing', 'البسطة'],
  'Serrure : {count} fragment sur 3': ['Lock: {count} of 3 fragments', 'القفل: {count} من 3 قطع'],
  'Serrure : {count} fragments sur 3': ['Lock: {count} of 3 fragments', 'القفل: {count} من 3 قطع'],
  '« Je reviens »': ['“I’ll be back”', '«سأعود»'],
  'Fragment : il entrera dans la serrure': ['Fragment: it will fit the lock', 'القطعة: ستدخل في القفل'],
  'Fragment gravé d’un N : la serrure le refuse': ['Fragment carved with an N: the lock rejects it', 'قطعة محفور عليها N: يرفضها القفل'],
  'Fragment : pas encore examiné': ['Fragment: not examined yet', 'القطعة: لم تُفحص بعد'],
  'Mon bracelet : code {of}': ['My bracelet: {name}’s code', 'سواري: رمز {name}'],
  '{name} m’a montré': ['{name} showed me', '[name:أراني|أرتني] {name}'],
  '{name} m’a chuchoté': ['{name} whispered to me', '[name:همس|همست] لي {name}'],
  'Dans le coffre : {object}': ['In the locker: {object}', 'في الخزانة: {object}'],
  // --- Bilan ---
  '[who:Éliminé|Éliminée] : le sol de verre est descendu': [
    'Eliminated: the glass floor went down', '[who:أُقصي|أُقصيت]: نزلت الأرضية الزجاجية',
  ],
  'Ce qui s’est passé': ['What happened', 'ما الذي حدث'],
  'Promesse tenue : {names}.': ['Promise kept: {names}.', 'وعد تحقّق: {names}.'],
  '« Je reviens », puis personne : {names}.': ['“I’ll be back”, then nobody: {names}.', '«سأعود»، ثم لا أحد: {names}.'],
  'Monter à l’étage 2': ['Go up to floor 2', 'الصعود إلى الطابق 2'],
  'Recommencer l’étage': ['Restart the floor', 'إعادة الطابق'],
}
