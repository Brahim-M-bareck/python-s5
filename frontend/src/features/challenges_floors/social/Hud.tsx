import type { PublicState } from "./types";
import { characterName, portraitPath } from "./labels";

export interface HudProps {
  state: PublicState;
  floorNumber: number;
  floorTitle: string;
  turn: number;
  maxTurns: number;
  reactor?: { deposited: number; required: number };
}

/**
 * Dedicated top HUD bar in RTL Arabic.
 * Separates floor/turn/challenge/AI status from player resources.
 */
export function Hud({ state, floorNumber, floorTitle, turn, maxTurns, reactor }: HudProps) {
  const me = state.group.find((g) => g.is_player);
  const integrity = Math.max(0, Math.min(100, me?.integrity ?? 0));
  const integrityTone = integrity <= 35 ? "danger" : integrity <= 65 ? "warn" : "good";
  const aiMode = state.ai_status?.mode;
  const llmCount = state.ai_status?.llm_proposals ?? 0;
  const fbCount = state.ai_status?.fallback_proposals ?? 0;
  let aiLabel = "الذكاء: محلي";
  let aiClass = "local";
  if (aiMode && aiMode !== "deterministic") {
    if (llmCount > 0 && fbCount === 0) {
      aiLabel = "الذكاء: مباشر";
      aiClass = "live";
    } else if (llmCount > 0 && fbCount > 0) {
      aiLabel = `الذكاء: هجين (${llmCount}/${fbCount})`;
      aiClass = "mixed";
    } else if (fbCount > 0) {
      aiLabel = "الذكاء: احتياطي";
      aiClass = "local";
    } else {
      aiLabel = "الذكاء: جاهز";
      aiClass = "live";
    }
  }

  return (
    <header className="hud-bar" dir="rtl" aria-label="شريط المعلومات">
      <div className="hud-group hud-meta">
        <span className="hud-badge hud-floor">الطابق {String(floorNumber).padStart(2, "0")}</span>
        <span className="hud-challenge">{floorTitle}</span>
        <span className="hud-badge hud-turn">الدور {turn} من {maxTurns}</span>
        {aiMode && (
          <span
            className={`hud-badge hud-ai ${aiClass}`}
            title={`${state.ai_status?.model ?? ""} — مباشر: ${llmCount}، احتياطي: ${fbCount}`}
          >
            {aiLabel}
          </span>
        )}
      </div>

      <div className="hud-group hud-stats">
        {reactor && (
          <div className="hud-stat hud-reactor" aria-label="حالة المفاعل">
            <span className="hud-stat-label">المفاعل</span>
            <strong className="hud-stat-value">{reactor.deposited} من {reactor.required}</strong>
          </div>
        )}
        <div className="hud-stat hud-credits" aria-label="الرصيد">
          <span className="hud-stat-label">الرصيد</span>
          <strong className="hud-stat-value">{me?.credits ?? 0} قرش</strong>
        </div>
        <div className="hud-stat hud-integrity" aria-label="السلامة">
          <span className="hud-stat-label">السلامة</span>
          <div className="integrity-track" aria-hidden>
            <div className={`integrity-fill ${integrityTone}`} style={{ width: `${integrity}%` }} />
          </div>
          <strong className="hud-stat-value">{integrity}/100</strong>
        </div>
        <div className="hud-player-chip">
          <img
            src={portraitPath(me?.id ?? "victor", "neutre")}
            alt={characterName(me?.id ?? "victor")}
            className="hud-portrait"
            width={28}
            height={28}
          />
          <span>أنت · {characterName(me?.id ?? "victor")}</span>
        </div>
      </div>
    </header>
  );
}
