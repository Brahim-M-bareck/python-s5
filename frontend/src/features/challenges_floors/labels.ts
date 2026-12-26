const CHARACTER_NAME: Record<string, string> = {
  victor: "فيكتور",
  lena: "لينا",
  adrian: "أدريان",
  emma: "إيما",
  system: "النظام",
};
export const characterName = (id: string) => CHARACTER_NAME[id] ?? id;

export const waitingVerb = (id: string) =>
  id === "lena" || id === "emma" ? "تنتظر" : "ينتظر";

const IMPRESSION_LABEL: Record<string, string> = {
  ALLY: "حليف",
  NEUTRAL: "محايد",
  WARY: "متيقّظ",
  HOSTILE: "معادٍ",
};
export const impressionLabel = (code: string) => IMPRESSION_LABEL[code] ?? code;

const CHOICE_LABEL: Record<string, string> = {
  cooperate: "التعاون",
  keep_reward: "الاحتفاظ بالمكافأة",
  abstain: "الامتناع",
};
export const choiceLabel = (c: string) => CHOICE_LABEL[c] ?? c;

const ITEM_LABEL: Record<string, string> = {
  energy_cell: "خلية طاقة",
  repair_kit: "مجموعة إصلاح",
  public_document: "وثيقة عامة موثّقة",
  confidential_document: "وثيقة عامة موثّقة",
  protection_token: "شارة حماية",
};
export const itemLabel = (code: string) => ITEM_LABEL[code] ?? code;

export const PUZZLE_SYMBOLS = ["☥", "✦", "☢", "✧", "◆", "★", "●", "▲"] as const;

const SYMBOL_LABEL: Record<string, string> = {
  "☥": "هلال",
  "✦": "نجمة رباعية",
  "☢": "إشعاع",
  "✧": "بريق",
  "◆": "معيّن",
  "★": "شمس",
  "●": "دائرة",
  "▲": "مثلث",
};
export const symbolLabel = (sym: string) => SYMBOL_LABEL[sym] ?? sym;

// Asset filenames under /design/characters/ use fixed slugs.
export type Expression =
  | "neutre"
  | "souriant"
  | "colere"
  | "effraye"
  | "mefiant"
  | "triste"
  | "trahison"
  | "resigne";

export const portraitPath = (id: string, expr: Expression = "neutre") =>
  `/design/characters/${id}-${expr}.png`;

export const expressionForVote = (choice: string, eliminated: boolean): Expression =>
  eliminated ? "triste" : choice === "cooperate" ? "souriant" : choice === "keep_reward" ? "mefiant" : "neutre";

const FACT_LABEL: Record<string, string> = {
  FLOOR2_DOCUMENT_VERIFIED_doc_1: "تم توثيق مستند رسمي في الطابق الثاني.",
  FLOOR2_FRAGMENT_SHARED: "تمت مشاركة جزء من المعلومات العامة في الطابق الثاني.",
  FLOOR2_DOOR_OPENED: "تم فتح بوابة الطابق الثاني بنجاح.",
  FLOOR2_VERIFIED_FACT: "حقيقة عامة موثّقة من الطابق الثاني.",
};
export const publicFactLabel = (code: string) => FACT_LABEL[code] ?? code;

const CLEARANCE_LABEL: Record<string, string> = {
  reactor_contributor: "تأهّل: مساهمة في المفاعل",
  reactor_success: "تأهّل: مساهمة في المفاعل",
  document_clearance: "تأهّل: وثيقة عامة موثّقة",
  token_clearance: "تأهّل: شارة حماية",
  protected_emergency_exit: "تأهّل: خروج طارئ محمي بشارة",
  not_cleared_no_contribution: "غير مؤهّل: بلا مساهمة أو تصريح",
  emergency_exit: "غير مؤهّل: خروج طارئ (−20 سلامة)",
};
export const clearanceLabel = (code?: string) => (code ? (CLEARANCE_LABEL[code] ?? code) : "—");
