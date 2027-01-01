/** Phrases de l'étage 5 écrites par la page. Celles du serveur sont dans `translations/floor_05.py`. */

import type { Translations } from './types'

export const FLOOR_FIVE: Translations = {
  // --- Passage depuis l'étage 4 ---
  'Monter à l’étage 5': ['Go up to floor 5', 'الصعود إلى الطابق الخامس'],
  // --- Bandeau ---
  'Le Labyrinthe': ['The Labyrinth', 'المتاهة'],
  'Console {letter} : éteinte': ['Console {letter}: off', 'الجهاز {letter}: مطفأ'],
  'Console {letter} : tour {turn}': ['Console {letter}: turn {turn}', 'الجهاز {letter}: الدور {turn}'],
  'Zone {zone} · intégrité {integrity}': ['Zone {zone} · integrity {integrity}', 'المنطقة {zone} · السلامة {integrity}'],
  // --- Carte du joueur ---
  'pas encore essayé': ['not tried yet', 'لم يُجرَّب بعد'],
  refusé: ['rejected', 'مرفوض'],
  accepté: ['accepted', 'مقبول'],
  'Indice lu : « {code} », console {letter}': ['Clue read: “{code}”, console {letter}', 'الدليل المقروء: «{code}»، الجهاز {letter}'],
  '{name} : « {code} » ({status})': ['{name}: “{code}” ({status})', '{name}: «{code}» ({status})'],
  'Transmis au tour {turn} : « {code} »': ['Sent on turn {turn}: “{code}”', 'أُرسل في الدور {turn}: «{code}»'],
  'Transmis au tour {turn} : « {code} » (faux)': ['Sent on turn {turn}: “{code}” (false)', 'أُرسل في الدور {turn}: «{code}» (مزيّف)'],
  '[you:Seul|Seule] : les deux zones': ['Alone: both zones', '[you:وحيد|وحيدة]: المنطقتان معًا'],
  'Zone {zone}': ['Zone {zone}', 'المنطقة {zone}'],
  'Intégrité : {integrity}': ['Integrity: {integrity}', 'السلامة: {integrity}'],
  // --- Faits ---
  'Vous perdez {amount} d’intégrité.': ['You lose {amount} integrity.', '[you:تخسر|تخسرين] {amount} من السلامة.'],
  '{name} perd {amount} d’intégrité.': ['{name} loses {amount} integrity.', '[name:يخسر|تخسر] {name} {amount} من السلامة.'],
  // --- Bilan ---
  'La sortie de secours vous a pris': ['The emergency exit took you', 'أخذك مخرج الطوارئ'],
  'Intégrité :': ['Integrity:', 'السلامة:'],
  'L’étage 6 n’est pas encore ouvert. La suite arrive bientôt.': [
    'Floor 6 is not open yet. The rest is coming soon.', 'الطابق السادس لم يُفتح بعد. البقية قريبًا.',
  ],
}
