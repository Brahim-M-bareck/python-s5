/** Textes de l'interface du Tribunal ; les descriptions de preuves viennent du serveur. */

import type { Translations } from './types'

export const FLOOR_SEVEN: Translations = {
  'Le Tribunal': ['The Tribunal', 'المحكمة'],
  'Scrutin secret': ['Secret ballot', 'اقتراع سري'],
  'Délibération': ['Deliberation', 'المداولة'],
  'Preuves publiques : {count}': ['Public evidence: {count}', 'الأدلة المعلنة: {count}'],
  'Vos preuves non publiées': ['Your unpublished evidence', 'أدلتك غير المنشورة'],
  'Aucune preuve privée à présenter.': ['No private evidence to present.', 'لا دليل خاص لعرضه.'],
  '[who:Condamné|Condamnée]': ['Convicted', '[who:مُدان|مُدانة]'],
  'Votre participation à l’expérience est terminée.': [
    'Your participation in the experiment has ended.', 'انتهت مشاركتك في التجربة.',
  ],
  'L’étage 8 n’est pas encore ouvert. La suite arrive bientôt.': [
    'Floor 8 is not open yet. More is coming soon.', 'الطابق الثامن لم يُفتح بعد. البقية قريبًا.',
  ],
}
