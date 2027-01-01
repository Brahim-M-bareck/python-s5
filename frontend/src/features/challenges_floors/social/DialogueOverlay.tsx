import { useEffect, useState } from "react";
import { useSay, type Sayable } from "../shared/language";
import { characterName, portraitPath } from "./labels";

type MessageSource = "system" | "character";

export interface IncomingMessage {
  speaker: string;
  speakerId: string;
  /** A French source sentence or a server sentence in three languages: shown through `say`. */
  text: Sayable;
  type: MessageSource;
  addressedToVictor?: boolean;
}

export interface DialogueDecision {
  prompt: string;
  onAccept: () => void;
  onRefuse: () => void;
}

export interface DialogueQuickAction {
  label: string;
  onClick: () => void;
  disabled?: boolean;
}

interface DialogueProps {
  message: IncomingMessage | null;
  isOpen: boolean;
  onClose: () => void;
  queueIndex?: number;
  queueTotal?: number;
  decision?: DialogueDecision | null;
  quickActions?: DialogueQuickAction[];
  quickActionsHint?: string;
  onDismissAll?: () => void;
}

/**
 * Dedicated conversation panel anchored cleanly at the bottom of the map stage.
 * Always shows speaker portrait, speaker badge, readable text (chosen language), queue
 * counter, contextual offer decisions, and optional follow-up talk actions.
 */
export function DialogueOverlay({
  message,
  isOpen,
  onClose,
  queueIndex = 1,
  queueTotal = 1,
  decision = null,
  quickActions,
  quickActionsHint,
  onDismissAll,
}: DialogueProps) {
  const say = useSay();
  const [reveal, setReveal] = useState<{ key: string; n: number }>({ key: "", n: 0 });
  const text = message ? say(message.text) : "";
  const words = text.split(/\s+/).filter(Boolean);
  const msgKey = message ? `${message.speakerId}:${text}` : "";
  const shownWords = reveal.key === msgKey ? reveal.n : 0;
  const complete = shownWords >= words.length;

  useEffect(() => {
    if (!message || !isOpen) return;
    const total = text.split(/\s+/).filter(Boolean).length;
    let i = 0;
    const id = window.setInterval(() => {
      i += 1;
      setReveal({ key: msgKey, n: i });
      if (i >= total) window.clearInterval(id);
    }, 85);
    return () => window.clearInterval(id);
  }, [msgKey, isOpen]); // eslint-disable-line react-hooks/exhaustive-deps

  if (!isOpen || !message) return null;

  const speakerId = message.speakerId || "system";
  const displaySpeaker = characterName(speakerId);
  const showPortrait = speakerId !== "system";
  const hasMore = queueIndex < queueTotal;

  const revealAll = () => setReveal({ key: msgKey, n: words.length });
  const handleAdvance = () => {
    if (!complete) {
      revealAll();
      return;
    }
    onClose();
  };

  return (
    <section
      className="dialogue-panel"
      data-testid="dialogue-bubble"
      data-speaker={speakerId}
      role="dialog"
      aria-label={say("Conversation avec {name}", { name: displaySpeaker })}
      onPointerDown={(e) => e.stopPropagation()}
      onMouseDown={(e) => e.stopPropagation()}
    >
      <div className="dialogue-avatar-col">
        {showPortrait ? (
          <img
            src={portraitPath(speakerId, "neutre")}
            alt={displaySpeaker}
            className="dialogue-portrait"
            width={64}
            height={64}
          />
        ) : (
          <div className="dialogue-system-icon" aria-hidden>✦</div>
        )}
      </div>

      <div className="dialogue-body" onClick={() => { if (!complete) revealAll(); }}>
        <div className="dialogue-header">
          <span className="dialogue-speaker-name">{displaySpeaker}</span>
          {queueTotal > 1 && (
            <span className="dialogue-counter">{say("Message {index} sur {total}", { index: queueIndex, total: queueTotal })}</span>
          )}
        </div>
        <p className="dialogue-text">
          {complete ? text : words.slice(0, shownWords).join(" ")}
        </p>

        {decision && (
          <div className="dialogue-decision" data-testid="dialogue-decision">
            <span className="dialogue-decision-prompt">{decision.prompt}</span>
            <div className="dialogue-decision-actions">
              <button type="button" className="btn-primary btn-sm" onClick={decision.onAccept}>
                {say("Accepter (oui)")}
              </button>
              <button type="button" className="btn-secondary btn-sm" onClick={decision.onRefuse}>
                {say("Refuser (non)")}
              </button>
            </div>
          </div>
        )}

        {!decision && quickActions && quickActions.length > 0 && (
          <div className="dialogue-quick-actions" data-testid="dialogue-quick-actions">
            {quickActionsHint && (
              <p className="dock-card-subtitle" data-testid="dialogue-share-hint">{quickActionsHint}</p>
            )}
            {quickActions.map((qa) => (
              <button
                key={qa.label}
                type="button"
                className="btn-secondary btn-sm"
                disabled={qa.disabled}
                onClick={qa.onClick}
              >
                {qa.label}
              </button>
            ))}
          </div>
        )}
      </div>

      <div className="dialogue-controls">
        {!decision && (
          <button type="button" className="btn-primary btn-sm" onClick={handleAdvance}>
            {!complete ? say("Afficher le texte") : hasMore ? say("Suivant") : say("Fermer")}
          </button>
        )}
        {hasMore && !decision && onDismissAll && (
          <button type="button" className="btn-ghost btn-sm" onClick={onDismissAll}>
            {say("Tout passer")}
          </button>
        )}
      </div>
    </section>
  );
}
