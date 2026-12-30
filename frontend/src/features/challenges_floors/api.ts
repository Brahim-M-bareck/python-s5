import { tr, type Sayable } from "./shared/language";
import { SERVER } from "./shared/server";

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
 * Transitional (until R-07): the floor 3-4 panels are written in Arabic only, so the server's
 * three-language sentences are shown in Arabic there. R-07 moves the panels to `say`.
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

const BASE = SERVER;

export async function loadTransitionFixture(): Promise<Record<string, unknown>> {
  const r = await fetch("/design/floor2-output.fixture.json");
  if (!r.ok) throw new Error(`تعذّر تحميل بيانات الانتقال (${r.status})`);
  return r.json() as Promise<Record<string, unknown>>;
}

export async function createGame(
  playerRole = "victor",
  previousFloorResult?: Record<string, unknown> | null,
): Promise<PublicState> {
  const r = await fetch(`${BASE}/games`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ player_role: playerRole, previous_floor_result: previousFloorResult ?? null }),
  });
  if (!r.ok) throw new Error(`تعذّر إنشاء الجلسة (${r.status})`);
  return r.json() as Promise<PublicState>;
}

export async function getGame(id: string): Promise<PublicState> {
  const r = await fetch(`${BASE}/games/${id}`);
  if (!r.ok) throw new Error(`تعذّر جلب حالة اللعبة (${r.status})`);
  return r.json() as Promise<PublicState>;
}

export async function playFloor3(
  id: string,
  choice: string,
  pledges: Array<Record<string, string>>,
  destination?: [number, number] | null,
  puzzle?: string[] | null,
) {
  const r = await fetch(`${BASE}/games/${id}/floor3/turn`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ choice, pledges, destination: destination ?? null, puzzle: puzzle ?? null }),
  });
  if (!r.ok) throw new Error(`تعذّر تنفيذ دور الطابق 3 (${r.status}): ${await r.text()}`);
  return r.json() as Promise<{ status: string; projection: PublicState }>;
}

export async function playFloor4(
  id: string,
  actions: Array<Record<string, unknown>>,
  destination?: [number, number] | null,
) {
  const r = await fetch(`${BASE}/games/${id}/floor4/turn`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ actions, destination: destination ?? null }),
  });
  if (!r.ok) throw new Error(`تعذّر تنفيذ دور الطابق 4 (${r.status}): ${await r.text()}`);
  return r.json() as Promise<{ status: string; projection: PublicState }>;
}

export interface TalkReply {
  message: { speaker: string; speakerId: string; text: Sayable; type: "system" | "character" };
  decision: { kind: string; from: string } | null;
  pledge: Record<string, unknown> | null;
  clue?: { from?: string; text?: Sayable; shared_with?: string; hint?: Sayable } | null;
  topic: string;
  floor: number;
  projection?: PublicState;
}

/** Conversation with a character: server-side, memory-backed. */
export async function talk(
  id: string,
  target: string,
  answer?: boolean,
  topic?: string,
): Promise<TalkReply> {
  const r = await fetch(`${BASE}/games/${id}/talk`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ target, answer: answer ?? null, topic: topic ?? null }),
  });
  if (!r.ok) throw new Error(`تعذّر التواصل مع الشخصية (${r.status}): ${await r.text()}`);
  return r.json() as Promise<TalkReply>;
}
