/** Interface seulement : aucun titre ni corps de dossier dans ce catalogue public. */

import type { Translations } from './types'

export const FLOOR_EIGHT: Translations = {
  'La Vérité': ['The Truth', 'الحقيقة'],
  'Stations activées : {count} sur {required}': ['Stations activated: {count} of {required}', 'المحطات المفعّلة: {count} من {required}'],
  'Activée': ['Activated', 'مفعّلة'],
  'Inactive': ['Inactive', 'غير مفعّلة'],
  'Espace de lecture': ['Reading area', 'مساحة القراءة'],
  'Lire ne publie rien. Seul le propriétaire peut publier après lecture.': [
    'Reading publishes nothing. Only the owner may publish after reading.',
    'القراءة لا تنشر شيئًا. لا ينشر الدوسيه إلا صاحبه بعد قراءته.',
  ],
  'Aucun dossier lu ou publié à afficher.': ['No read or published dossiers to display.', 'لا دوسيهات مقروءة أو منشورة لعرضها.'],
  'Public': ['Public', 'معلن'],
  'Lecture privée': ['Private reading', 'قراءة خاصة'],
  'Vos autorisations de lecture': ['Your reading permissions', 'أذونات القراءة الخاصة بك'],
  '{owner} autorise {grantee} à lire son dossier.': [
    '{owner} allows {grantee} to read their dossier.',
    '[owner:يسمح|تسمح] {owner} لـ{grantee} بقراءة [owner:دوسيهه|دوسيهها].',
  ],
  'L’étage 9 n’est pas encore ouvert. Votre progression est sauvegardée.': [
    'Floor 9 is not open yet. Your progress is saved.',
    'الطابق التاسع لم يُفتح بعد. تم حفظ تقدّمك.',
  ],
}
