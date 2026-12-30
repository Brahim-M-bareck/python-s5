/** Phrases des écrans communs : choix du personnage, panneaux, dialogue et erreurs. */

import type { Translations } from './types'

export const COMMON: Translations = {
  // --- Assemblage ---
  '{list}, {item}': ['{list}, {item}', '{list}، {item}'],
  '{list} et {last}': ['{list} and {last}', '{list} و{last}'],
  '{a} {b}': ['{a} {b}', '{a} {b}'],
  '{label}. {hint}': ['{label}. {hint}', '{label}. {hint}'],
  '{who} : {text}': ['{who}: {text}', '{who}: {text}'],
  // --- Noms ---
  Victor: ['Victor', 'فيكتور'],
  Lena: ['Lena', 'لينا'],
  Adrian: ['Adrian', 'أدريان'],
  Emma: ['Emma', 'إيما'],
  Vous: ['You', 'أنت'],
  vous: ['you', 'أنت'],
  '{name} (vous)': ['{name} (you)', '{name} (أنت)'],
  AXIOME: ['AXIOME', 'AXIOME'],
  'L’ARCHIVISTE': ['THE ARCHIVIST', 'أمين الأرشيف'],
  // --- Choix du personnage et reprise ---
  'Quatre personnes. Une porte. Quelqu’un doit la tenir.': [
    'Four people. One door. Someone has to hold it.', 'أربعة أشخاص. باب واحد. وعلى أحدهم أن يمسكه.',
  ],
  'Reprise de la partie…': ['Resuming your game…', 'جارٍ استئناف اللعبة…'],
  Réessayer: ['Try again', 'إعادة المحاولة'],
  'Nouvelle partie': ['New game', 'لعبة جديدة'],
  // --- Pièce ---
  'Couper le son': ['Mute', 'كتم الصوت'],
  'Activer le son': ['Unmute', 'تشغيل الصوت'],
  'Espace pour continuer': ['Space to continue', 'المسافة للمتابعة'],
  'Que faites-vous ?': ['What do you do?', 'ما قرارك؟'],
  'Un souvenir revient. {text}': ['A memory returns. {text}', 'تعود ذكرى. {text}'],
  'Tour {turn} sur {max}': ['Turn {turn} of {max}', 'الدور {turn} من {max}'],
  'Masquer la règle': ['Hide the rule', 'إخفاء القاعدة'],
  'Lire la règle': ['Read the rule', 'قراءة القاعدة'],
  '{count} point': ['{count} point', '{count} نقطة'],
  '{count} points': ['{count} points', '{count} نقاط'],
  '{sign}{count} point': ['{sign}{count} point', '{sign}{count} نقطة'],
  '{sign}{count} points': ['{sign}{count} points', '{sign}{count} نقاط'],
  '[who:Éliminé|Éliminée]': ['Eliminated', '[who:أُقصي|أُقصيت]'],
  Confiance: ['Trust', 'ثقة'],
  Neutre: ['Neutral', 'حياد'],
  Méfiance: ['Wary', 'حذر'],
  Hostilité: ['Hostile', 'عداء'],
  'vous fait confiance': ['trusts you', '[who:يثق|تثق] بك'],
  'reste neutre': ['stays neutral', '[who:محايد|محايدة]'],
  'se méfie de vous': ['is wary of you', '[who:يحذر|تحذر] منك'],
  'vous en veut': ['holds a grudge against you', '[who:غاضب|غاضبة] منك'],
  // --- Bilans ---
  'Points :': ['Points:', 'النقاط:'],
  'Vos décisions': ['Your decisions', 'قراراتك'],
  'Vous n’avez rien décidé. C’est aussi un choix.': [
    'You decided nothing. That is a choice too.', 'لم تتخذ أي قرار. وهذا أيضًا اختيار.',
  ],
  'Le sol de verre vous emporte.': ['The glass floor takes you.', 'الأرضية الزجاجية تأخذك.'],
  'Le sol de verre emporte {name}.': ['The glass floor takes {name}.', 'الأرضية الزجاجية تأخذ {name}.'],
  // --- Erreurs, y compris celles du serveur ---
  'Ce tour a déjà été joué. Voici où en est la partie.': [
    'This turn has already been played. Here is where the game stands.', 'لُعب هذا الدور من قبل. هذا هو وضع اللعبة الآن.',
  ],
  'Ce tour a déjà été joué.': ['This turn has already been played.', 'لُعب هذا الدور من قبل.'],
  'La pièce n’a pas pu se charger. Votre partie est sauvegardée.': [
    'The room could not be loaded. Your game is saved.', 'تعذّر تحميل الغرفة. لعبتك محفوظة.',
  ],
  'Une animation a échoué. La partie est sauvegardée.': [
    'An animation failed. Your game is saved.', 'تعذّر عرض أحد المشاهد. لعبتك محفوظة.',
  ],
  'Le serveur du jeu ne répond pas. Vérifiez qu’il est lancé.': [
    'The game server is not responding. Check that it is running.', 'خادم اللعبة لا يستجيب. يُرجى التأكد من أنه يعمل.',
  ],
  'Erreur du serveur.': ['Server error.', 'خطأ في الخادم.'],
  'Jeton de partie manquant.': ['Game token missing.', 'رمز جلسة اللعبة مفقود.'],
  'Partie introuvable.': ['Game not found.', 'لم يُعثر على اللعبة.'],
  'Cette action n’est pas possible.': ['This action is not possible.', 'هذا الفعل غير ممكن.'],
  'La partie n’a pas pu être sauvegardée. Réessayez.': [
    'The game could not be saved. Try again.', 'تعذّر حفظ اللعبة. يُرجى المحاولة من جديد.',
  ],
  'Cet étage n’est pas encore jouable.': ['This floor is not playable yet.', 'هذا الطابق غير قابل للعب بعد.'],
}
