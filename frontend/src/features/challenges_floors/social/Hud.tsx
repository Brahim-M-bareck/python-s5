import { useSay } from "../shared/language";
import { LanguageSwitch } from "../shared/LanguageSwitch";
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
 * Top HUD bar: floor/turn/challenge/AI status, then the player's resources.
 * Text goes through `say`, so it follows the chosen language and reading direction.
 */
export function Hud({ state, floorNumber, floorTitle, turn, maxTurns, reactor }: HudProps) {
  const say = useSay();
  const me = state.group.find((g) => g.is_player);
  const integrity = Math.max(0, Math.min(100, me?.integrity ?? 0));
  const integrityTone = integrity <= 35 ? "danger" : integrity <= 65 ? "warn" : "good";
  const aiMode = state.ai_status?.mode;
  const llmCount = state.ai_status?.llm_proposals ?? 0;
  const fbCount = state.ai_status?.fallback_proposals ?? 0;
  let aiLabel = say("IA : locale");
  let aiClass = "local";
  if (aiMode && aiMode !== "deterministic") {
    if (llmCount > 0 && fbCount === 0) {
      aiLabel = say("IA : en direct");
      aiClass = "live";
    } else if (llmCount > 0 && fbCount > 0) {
      aiLabel = say("IA : hybride ({llm}/{fallback})", { llm: llmCount, fallback: fbCount });
      aiClass = "mixed";
    } else if (fbCount > 0) {
      aiLabel = say("IA : secours");
      aiClass = "local";
    } else {
      aiLabel = say("IA : prête");
      aiClass = "live";
    }
  }

  return (
    <header className="hud-bar" aria-label={say("Barre d’informations")}>
      <div className="hud-group hud-meta">
        <LanguageSwitch />
        <span className="hud-badge hud-floor">{say("Étage {number}", { number: String(floorNumber).padStart(2, "0") })}</span>
        <span className="hud-challenge">{floorTitle}</span>
        <span className="hud-badge hud-turn">{say("Tour {turn} sur {max}", { turn, max: maxTurns })}</span>
        {aiMode && (
          <span
            className={`hud-badge hud-ai ${aiClass}`}
            title={say("{model} — en direct : {llm}, secours : {fallback}", { model: state.ai_status?.model ?? "", llm: llmCount, fallback: fbCount })}
          >
            {aiLabel}
          </span>
        )}
      </div>

      <div className="hud-group hud-stats">
        {reactor && (
          <div className="hud-stat hud-reactor" aria-label={say("État du réacteur")}>
            <span className="hud-stat-label">{say("Réacteur")}</span>
            <strong className="hud-stat-value">{say("{done} sur {total}", { done: reactor.deposited, total: reactor.required })}</strong>
          </div>
        )}
        <div className="hud-stat hud-credits" aria-label={say("Crédits")}>
          <span className="hud-stat-label">{say("Crédits")}</span>
          <strong className="hud-stat-value">{say("{count} CR", { count: me?.credits ?? 0 })}</strong>
        </div>
        <div className="hud-stat hud-integrity" aria-label={say("Intégrité")}>
          <span className="hud-stat-label">{say("Intégrité")}</span>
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
          <span>{say("Vous · {name}", { name: characterName(me?.id ?? "victor") })}</span>
        </div>
      </div>
    </header>
  );
}
