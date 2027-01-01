/** Phrases de l'étage 6 écrites par la page. Celles du serveur sont dans `translations/floor_06.py`. */

import type { Translations } from './types'

export const FLOOR_SIX: Translations = {
  // --- Bandeau ---
  'La Pénurie': ['The Shortage', 'الشُّحّ'],
  'Distributeur : {count}': ['Dispenser: {count}', 'الموزّع: {count}'],
  'Fonds : {amount} sur {price}': ['Fund: {amount} of {price}', 'الصندوق: {amount} من {price}'],
  'Fonds : unité payée': ['Fund: unit paid', 'الصندوق: الوحدة مدفوعة'],
  '[who:Protégé|Protégée] · intégrité {integrity}': [
    'Protected · integrity {integrity}', '[who:محميّ|محميّة] · السلامة {integrity}',
  ],
  'Sans protection · intégrité {integrity}': [
    'Unprotected · integrity {integrity}', 'بلا حماية · السلامة {integrity}',
  ],
  // --- Carte du joueur ---
  'Sans protection': ['Unprotected', 'بلا حماية'],
  '[you:Protégé|Protégée] par vous-même': ['Protected by yourself', '[you:محميّ|محميّة] بنفسك'],
  '[you:Protégé|Protégée] par {name}': ['Protected by {name}', '[you:محميّ|محميّة] بفضل {name}'],
  'Crédits : {count}': ['Credits: {count}', 'القروش: {count}'],
  'Jetons de protection : {count}': ['Protection tokens: {count}', 'رموز الحماية: {count}'],
  'Vous avez fait votre attribution.': ['You have made your assignment.', '[you:استخدمتَ|استخدمتِ] حقّك في المنح.'],
  // --- Bilan ---
  'La pénalité vous a pris': ['The penalty took you', 'أخذتك العقوبة'],
  '[who:Protégé|Protégée]': ['Protected', '[who:محميّ|محميّة]'],
  'L’étage 7 n’est pas encore ouvert. La suite arrive bientôt.': [
    'Floor 7 is not open yet. More is coming soon.', 'الطابق السابع لم يُفتح بعد. البقية قريبًا.',
  ],
}
