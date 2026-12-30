/** Floors 3-4 public view and talk reply, as sent by `/games/{id}/plan`. */

import { tr, type Sayable } from "../shared/language";

export interface GroupMember {
  id: string;
  is_player: boolean;
  eliminated: boolean;
  credits: number;
  integrity: number;
  energy_cells: Record<string, number>;
  pos: [number, number];
  inventory: Record<string, number>;
  impressions: Record<string, string>;
}

/**
 * Transitional (until R-07b): the floor 3-4 panels are written in Arabic only, so the server's
 * three-language sentences are shown in Arabic there. R-07b moves the panels to `say`.
 */
export const panelText = (text: Sayable): string => tr(text).ar;

export interface PuzzleAttempt {
  guess: string[];
  exact: number;
  misplaced: number;
  turn: number;
}

export interface PuzzleHints {
  // Server sentences arrive in three languages (R-06): render them with `say`.
  victor_hint?: Sayable | null;
  public_clues?: Sayable[];
  own_clue?: Sayable | null;
  clues_received: boolean;
  clues?: Array<{ from: string; text: Sayable }>;
  shared_with?: string[];
  positions_known: number;
  wrong_attempts?: number;
  max_wrong_attempts?: number;
  attempts_history?: PuzzleAttempt[];
}

export interface AiStatus {
  mode: string;
  model: string;
  llm_proposals: number;
  fallback_proposals: number;
}

export interface Floor5Handoff {
  next_floor: number;
  emergency_exit: boolean;
  deposited_cells: number;
  required_cells?: number;
  floor3_solver?: string | null;
  characters: Array<{
    id: string;
    integrity: number;
    credits: number;
    deposited_cells?: number;
    repair_kits_used?: number;
    documents_held?: number;
    protection_token_held?: number;
    protection_token_used?: boolean;
    cleared?: boolean;
    cleared_via?: string;
    clearance_evidence?: {
      reactor_success: boolean;
      contributed_to_reactor: boolean;
      deposited_cells: number;
      repair_kits_used: number;
      has_verified_document: boolean;
      has_protection_token: boolean;
      floor3_solved_by_actor: boolean;
    };
  }>;
  public_events: string[];
}

export interface PublicState {
  session_id: string;
  player_role: string;
  global_turn: number;
  ai_status?: AiStatus;
  public_facts?: string[];
  player_private_note?: string;
  floor3: {
    floor: number;
    turn: number;
    max_turns: number;
    choices_revealed: boolean;
    votes: Record<string, string>;
    finished: boolean;
    success: boolean | null;
    eliminated_id: string | null;
    solver_id?: string | null;
    puzzle_hints?: PuzzleHints;
    pending_pledges?: Array<{ obligor: string; beneficiary: string; due_global_turn: number }>;
  };
  floor4: {
    turn: number;
    max_turns: number;
    deposited: number;
    required: number;
    reactor_slots?: boolean[];
    stock: Record<string, number>;
    prices: Record<string, number>;
    pending_pledges?: Array<{ obligor: string; beneficiary: string; amount: number; due_global_turn: number }>;
    finished: boolean;
    success: boolean | null;
    emergency_exit: boolean;
    deposited_by?: Record<string, number>;
    protected_actors?: string[];
    verified_document?: {
      public_facts: string[];
      floor4_deposited: number;
      floor4_required: number;
    } | null;
  };
  group: GroupMember[];
  events: Array<Record<string, unknown>>;
  floor5_handoff: Floor5Handoff | null;
}


export interface TalkReply {
  message: { speaker: Sayable; speakerId: string; text: Sayable; type: "system" | "character" };
  decision: { kind: string; from: string } | null;
  pledge: Record<string, unknown> | null;
  clue?: { from?: string; text?: Sayable; shared_with?: string; hint?: Sayable } | null;
  topic: string;
  floor: number;
  projection?: PublicState;
}

/** Conversation with a character: server-side, memory-backed. */
