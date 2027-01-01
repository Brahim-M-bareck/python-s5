/**
 * Labels of the floors 3–4 screens. Written in French (source); `say` shows them in the chosen
 * language through `translations/social.ts`.
 */

import { say } from "../shared/language";
import { FIRST_NAME, type CharacterId } from "../shared/types";

export const characterName = (id: string) =>
  id === "system" ? say("Système") : say(FIRST_NAME[id as CharacterId] ?? id);

const IMPRESSION_LABEL: Record<string, string> = {
  ALLY: "Allié",
  NEUTRAL: "Neutre",
  WARY: "Méfiant",
  HOSTILE: "Hostile",
};
export const impressionLabel = (code: string) => say(IMPRESSION_LABEL[code] ?? code);

const CHOICE_LABEL: Record<string, string> = {
  cooperate: "Coopérer",
  keep_reward: "Garder la récompense",
  abstain: "S’abstenir",
};
export const choiceLabel = (c: string) => say(CHOICE_LABEL[c] ?? c);

const ITEM_LABEL: Record<string, string> = {
  energy_cell: "Cellule d’énergie",
  repair_kit: "Kit de réparation",
  public_document: "Document public certifié",
  confidential_document: "Document public certifié",
  protection_token: "Badge de protection",
};
export const itemLabel = (code: string) => say(ITEM_LABEL[code] ?? code);

export const PUZZLE_SYMBOLS = ["☥", "✦", "☢", "✧", "◆", "★", "●", "▲"] as const;

const SYMBOL_LABEL: Record<string, string> = {
  "☥": "Croissant",
  "✦": "Étoile à quatre branches",
  "☢": "Radiation",
  "✧": "Éclat",
  "◆": "Losange",
  "★": "Soleil",
  "●": "Cercle",
  "▲": "Triangle",
};
export const symbolLabel = (sym: string) => say(SYMBOL_LABEL[sym] ?? sym);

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
  FLOOR2_DOCUMENT_VERIFIED_doc_1: "Un document officiel a été certifié à l’étage 2.",
  FLOOR2_FRAGMENT_SHARED: "Une partie des informations publiques a été partagée à l’étage 2.",
  FLOOR2_DOOR_OPENED: "La porte de l’étage 2 a été ouverte.",
  FLOOR2_VERIFIED_FACT: "Fait public certifié à l’étage 2.",
};
export const publicFactLabel = (code: string) => say(FACT_LABEL[code] ?? code);

const CLEARANCE_LABEL: Record<string, string> = {
  reactor_contributor: "Qualifié : contribution au réacteur",
  reactor_success: "Qualifié : contribution au réacteur",
  document_clearance: "Qualifié : document public certifié",
  token_clearance: "Qualifié : badge de protection",
  protected_emergency_exit: "Qualifié : sortie d’urgence protégée par un badge",
  not_cleared_no_contribution: "Non qualifié : ni contribution ni autorisation",
  emergency_exit: "Non qualifié : sortie d’urgence (−20 intégrité)",
};
export const clearanceLabel = (code?: string) => (code ? say(CLEARANCE_LABEL[code] ?? code) : "—");
