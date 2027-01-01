import "../social/social.css";
import { useCallback, useEffect, useMemo, useState } from "react";
import { say, tr, useLanguage } from "../shared/language";
import { FIRST_NAME, type CharacterId } from "../shared/types";
import type { PublicState, TalkReply } from "../social/types";
import { DialogueOverlay, type DialogueQuickAction, type IncomingMessage } from "../social/DialogueOverlay";
import { Hud } from "../social/Hud";
import {
  PUZZLE_SYMBOLS,
  characterName,
  choiceLabel,
  impressionLabel,
  portraitPath,
  symbolLabel,
} from "../social/labels";
import MapScene from "../social/MapScene";

export interface Floor3PanelProps {
  state: PublicState;
  busy?: boolean;
  errorMessage?: string | null;
  onClearError?: () => void;
  onStateUpdate?: (next: PublicState) => void;
  talk: (target: string, answer?: boolean, topic?: string) => Promise<TalkReply>;
  onSubmit: (
    choice: string,
    pledges: Array<Record<string, string>>,
    destination?: [number, number] | null,
    puzzle?: string[],
  ) => void;
  onContinue?: () => void;
  /** Leaves the finished game (game over after an elimination). */
  onQuit?: () => void;
}

function impressionClass(code: string): string {
  if (code === "ALLY") return "ally";
  if (code === "WARY") return "wary";
  if (code === "HOSTILE") return "hostile";
  return "";
}

function getLatestFloor3Notice(
  events: Array<Record<string, unknown>>,
): { idx: number; kind: "success" | "error"; text: string } | null {
  for (let i = events.length - 1; i >= 0; i -= 1) {
    const ev = events[i];
    const t = String(ev.type ?? "");
    if (t === "FLOOR3_DOOR_OPENED") {
      const text = ev.via === "cooperation"
        ? say("Deux personnes ont coopéré au même tour : la porte s’ouvre.")
        : say("Énigme de la porte résolue ! +3 CR et la récompense de la solution.");
      return { idx: i, kind: "success", text };
    }
    if (t === "FLOOR3_PUZZLE_FAILED_THRESHOLD") {
      return { idx: i, kind: "error", text: say("Trois essais faux : −10 d’intégrité.") };
    }
    if (t === "FLOOR3_PUZZLE_WRONG") {
      const attempts = Number(ev.wrong_attempts ?? 0);
      const exact = Number(ev.exact ?? 0);
      const misplaced = Number(ev.misplaced ?? 0);
      return {
        idx: i,
        kind: "error",
        text: say("Ordre incorrect (essai {attempts}) : bien placés {exact} · mal placés {misplaced}.", { attempts, exact, misplaced }),
      };
    }
    if (t === "FLOOR3_DEFECT_REWARD") {
      return { idx: i, kind: "success", text: say("Récompense gardée : +2 CR, en secret.") };
    }
    if (t === "FLOOR3_EXPIRED") {
      return {
        idx: i,
        kind: "error",
        text: say("Les cinq tours sont écoulés sans ouvrir la porte : {name} est éliminé[name:|e].", { name: FIRST_NAME[String(ev.eliminated ?? "") as CharacterId] ?? "" }),
      };
    }
  }
  return null;
}

function triggerMoveKey(code: string, down: boolean) {
  window.dispatchEvent(new KeyboardEvent(down ? "keydown" : "keyup", { code }));
}

export function FloorThree({
  state,
  busy,
  errorMessage,
  onClearError,
  onStateUpdate,
  talk: talkProp,
  onSubmit,
  onContinue,
  onQuit,
}: Floor3PanelProps) {
  useLanguage(); // re-render when the player changes the language
  const [choice, setChoice] = useState("abstain");
  const [pledges, setPledges] = useState<Array<Record<string, string>>>([]);
  const [pledgeTarget, setPledgeTarget] = useState(() =>
    state.group.find((g) => g.id !== state.player_role && !g.eliminated)?.id ?? "",
  );
  const [selected, setSelected] = useState<string[]>([]);
  const [puzzleOpen, setPuzzleOpen] = useState(false);
  const [mobileTab, setMobileTab] = useState<"decision" | "chars" | "puzzle">("decision");
  const [humanTile, setHumanTile] = useState<[number, number] | null>(null);
  const [queue, setQueue] = useState<IncomingMessage[]>([]);
  const [queueTotal, setQueueTotal] = useState(0);
  const [decision, setDecision] = useState<{ from: string } | null>(null);
  const [activeNpc, setActiveNpc] = useState<string | null>(null);
  const [localToast, setLocalToast] = useState<{ kind: "success" | "error"; text: string } | null>(null);
  const [dismissedEventIdx, setDismissedEventIdx] = useState(-1);

  const f3 = state.floor3;
  const hints = f3.puzzle_hints;
  const me = state.group.find((g) => g.is_player);
  const others = useMemo(
    () => state.group.filter((g) => g.id !== state.player_role && !g.eliminated),
    [state.group, state.player_role],
  );

  const latestNotice = getLatestFloor3Notice(state.events);
  const wrongAttempts = hints?.wrong_attempts ?? 0;
  const attemptsHistory = hints?.attempts_history ?? [];
  const receivedClues = hints?.clues ?? [];
  const publicClues = hints?.public_clues ?? [];
  const ownClue = hints?.own_clue ? say(hints.own_clue) : "";
  const sharedWith = hints?.shared_with ?? [];
  const current = queue[0] ?? null;

  // Never select the player or an eliminated role as a pledge target.
  const effectivePledgeTarget = others.some((g) => g.id === pledgeTarget)
    ? pledgeTarget
    : others[0]?.id ?? "";

  const you = FIRST_NAME[state.player_role as CharacterId] ?? "";
  const SHARE_HINT = "Offrez d’abord votre indice à un personnage hostile pour calmer son hostilité, puis demandez le sien.";
  const shareHint = say(SHARE_HINT);

  // Sequential introduction on floor entry (once per session), adapted to the chosen player.
  useEffect(() => {
    if (f3.turn !== 0) return;
    try {
      if (localStorage.getItem("axiome-intro3-" + state.session_id)) return;
    } catch { /* storage unavailable */ }
    const playerId = state.player_role;
    const intro: IncomingMessage[] = [{
      speaker: characterName("system"),
      speakerId: "system",
      type: "system",
      text: tr("{name}, nous voici dans la salle de l’énigme. Pour ouvrir la porte, il faut ranger quatre symboles — votre indice et les informations publiques sont dans le carnet. {hint}", {
        name: FIRST_NAME[playerId as CharacterId] ?? playerId, hint: tr(SHARE_HINT),
      }),
    }];
    const lines: Record<string, string> = {
      emma: "Souviens-toi : nous jouons tous pour gagner, mais partager des informations peut raccourcir le chemin.",
      adrian: "J’ai peut-être de quoi t’aider… mais je ne donne pas mes informations gratuitement.",
      lena: "Je ne partagerai mon information qu’avec celui qui apporte d’abord une vraie preuve.",
    };
    for (const g of others) {
      if (lines[g.id]) {
        intro.push({ speaker: characterName(g.id), speakerId: g.id, type: "character", text: lines[g.id] });
      }
    }
    const id = window.setTimeout(() => {
      try { localStorage.setItem("axiome-intro3-" + state.session_id, "1"); } catch { /* ignore */ }
      setQueue(intro);
      setQueueTotal(intro.length);
    }, 50);
    return () => window.clearTimeout(id);
  }, [f3.turn, state.session_id, state.player_role, others, shareHint]);

  const enqueue = useCallback((msgs: IncomingMessage[]) => {
    setQueue((q) => {
      const next = [...q, ...msgs];
      setQueueTotal(next.length);
      return next;
    });
  }, []);

  const advance = useCallback(() => {
    setQueue((q) => {
      const next = q.slice(1);
      if (next.length === 0) {
        setQueueTotal(0);
        setActiveNpc(null);
      }
      return next;
    });
  }, []);

  const dismissAll = useCallback(() => {
    setQueue([]);
    setQueueTotal(0);
    setDecision(null);
    setActiveNpc(null);
  }, []);

  const talkTo = useCallback(async (id: string, topic?: string) => {
    if (busy || f3.finished || decision || puzzleOpen || !others.some((g) => g.id === id)) return;
    setActiveNpc(id);
    try {
      const talk = talkProp;
      const r = await talk(id, undefined, topic);
      if (r.projection) onStateUpdate?.(r.projection);
      if (r.decision) setDecision({ from: id });
      const msg: IncomingMessage = {
        speaker: characterName(r.message.speakerId),
        speakerId: r.message.speakerId,
        type: r.message.type,
        text: r.message.text,
      };
      setQueue([msg]);
      setQueueTotal(1);
      if (topic === "request_clue" && r.clue?.text) {
        setLocalToast({ kind: "success", text: say("Indice reçu de {name} — ajouté au carnet de l’énigme.", { name: FIRST_NAME[id as CharacterId] ?? id }) });
      } else if (topic === "offer_clue" && r.clue?.shared_with) {
        setLocalToast({ kind: "success", text: say("Vous avez partagé votre indice avec {name}.", { name: FIRST_NAME[id as CharacterId] ?? id }) });
      }
    } catch {
      enqueue([{
        speaker: characterName("system"),
        speakerId: "system",
        type: "system",
        text: "Impossible de parler à ce personnage pour l’instant. Réessayez.",
      }]);
    }
  }, [f3.finished, decision, puzzleOpen, enqueue, onStateUpdate, talkProp, busy, others]);

  const answerDecision = useCallback(async (yes: boolean) => {
    if (!decision) return;
    const from = decision.from;
    const fromName = FIRST_NAME[from as CharacterId] ?? from;
    setDecision(null);
    try {
      const talk = talkProp;
      const r = await talk(from, yes);
      if (r.projection) onStateUpdate?.(r.projection);
      // The server records the accepted pledge itself; nothing to queue here.
      if (yes && r.pledge && r.pledge.beneficiary) {
        setLocalToast({ kind: "success", text: say("Votre engagement à coopérer avec {name} au prochain tour est enregistré.", { name: fromName }) });
      }
      const msgs: IncomingMessage[] = [
        {
          speaker: characterName(state.player_role),
          speakerId: state.player_role,
          type: "character",
          text: yes
            ? tr("D’accord, {name}, nous coopérons.", { name: fromName })
            : tr("Non, je ne coopère pas avec toi pour l’instant, {name}.", { name: fromName }),
        },
        {
          speaker: characterName(r.message.speakerId),
          speakerId: r.message.speakerId,
          type: r.message.type,
          text: r.message.text,
        },
      ];
      setQueue(msgs);
      setQueueTotal(msgs.length);
    } catch {
      enqueue([{
        speaker: characterName("system"),
        speakerId: "system",
        type: "system",
        text: "Impossible d’enregistrer votre réponse pour l’instant. Réessayez.",
      }]);
    }
  }, [decision, state.player_role, enqueue, onStateUpdate, talkProp]);

  const addPledge = () => {
    if (!effectivePledgeTarget || pledges.some((p) => p.beneficiary === effectivePledgeTarget)) return;
    setPledges((p) => [...p, { obligor: state.player_role, beneficiary: effectivePledgeTarget }]);
  };

  const removePledge = (beneficiary: string) => {
    setPledges((p) => p.filter((x) => x.beneficiary !== beneficiary));
  };

  const toggleSymbol = (sym: string) => {
    setSelected((s) => (s.length >= 4 ? s : [...s, sym]));
  };

  const removeSlot = (index: number) => {
    setSelected((s) => s.filter((_, i) => i !== index));
  };

  const confirmTurn = () => {
    setLocalToast(null);
    onSubmit(choice, pledges, humanTile, undefined);
    setPledges([]);
    setChoice("abstain");
  };

  const submitPuzzle = () => {
    if (selected.length !== 4) return;
    setLocalToast(null);
    onSubmit(choice, pledges, humanTile, selected);
    setPuzzleOpen(false);
    setSelected([]);
    setPledges([]);
  };

  const quickActions: DialogueQuickAction[] | undefined =
    activeNpc && !decision && current?.speakerId === activeNpc && !f3.finished
      ? [
          { label: say("Demander un indice"), onClick: () => void talkTo(activeNpc, "request_clue") },
          {
            label: sharedWith.includes(activeNpc) ? say("Indice déjà partagé") : say("Partager mon indice"),
            disabled: sharedWith.includes(activeNpc),
            onClick: () => void talkTo(activeNpc, "offer_clue"),
          },
        ]
      : undefined;

  const eliminated = Object.fromEntries(state.group.map((g) => [g.id, g.eliminated]));
  const queueIndex = queueTotal > 0 ? queueTotal - queue.length + 1 : 1;
  const activeToast = latestNotice && latestNotice.idx !== dismissedEventIdx ? latestNotice : null;

  return (
    <section className="floor-shell-layout" data-testid="floor3-screen">
      {/* 1. HUD Area */}
      <Hud
        state={state}
        floorNumber={3}
        floorTitle={say("L’énigme des quatre symboles")}
        turn={Math.min(f3.turn + 1, f3.max_turns)}
        maxTurns={f3.max_turns}
      />

      {/* 2. Unobstructed Map Stage */}
      <div className="stage-area">
        <div
          className="map-interaction-layer"
          style={{ pointerEvents: puzzleOpen ? "none" : "auto", position: "absolute", inset: 0 }}
        >
          <MapScene
            bg="/design/floor-03-map-trim.png"
            floor={3}
            humanId={state.player_role}
            positions={Object.fromEntries(state.group.map((g) => [g.id, g.pos]))}
            eliminated={eliminated}
            onHumanTile={setHumanTile}
            onCharacterClick={(id) => void talkTo(id)}
          />
        </div>

        {/* Mobile touch D-pad (shown on small/touch viewports only) */}
        {!puzzleOpen && !current && !f3.finished && (
          <div className="mobile-dpad" dir="ltr" aria-label={say("Boutons de déplacement tactiles")}>
            <button type="button" className="dpad-btn dpad-up" aria-label={say("Haut")}
              onPointerDown={() => triggerMoveKey("ArrowUp", true)} onPointerUp={() => triggerMoveKey("ArrowUp", false)} onPointerCancel={() => triggerMoveKey("ArrowUp", false)}>▲</button>
            <button type="button" className="dpad-btn dpad-left" aria-label={say("Gauche")}
              onPointerDown={() => triggerMoveKey("ArrowLeft", true)} onPointerUp={() => triggerMoveKey("ArrowLeft", false)} onPointerCancel={() => triggerMoveKey("ArrowLeft", false)}>◀</button>
            <button type="button" className="dpad-btn dpad-right" aria-label={say("Droite")}
              onPointerDown={() => triggerMoveKey("ArrowRight", true)} onPointerUp={() => triggerMoveKey("ArrowRight", false)} onPointerCancel={() => triggerMoveKey("ArrowRight", false)}>▶</button>
            <button type="button" className="dpad-btn dpad-down" aria-label={say("Bas")}
              onPointerDown={() => triggerMoveKey("ArrowDown", true)} onPointerUp={() => triggerMoveKey("ArrowDown", false)} onPointerCancel={() => triggerMoveKey("ArrowDown", false)}>▼</button>
          </div>
        )}

        {/* Notifications */}
        <div className="stage-toast-stack" aria-live="polite">
          {busy && <div className="stage-toast busy">{say("Les autres décident…")}</div>}
          {errorMessage && (
            <div className="stage-toast error" role="alert">
              <span>{errorMessage}</span>
              {onClearError && (
                <button type="button" className="stage-toast-close" aria-label={say("Fermer")} onClick={onClearError}>{"×"}</button>
              )}
            </div>
          )}
          {!errorMessage && localToast && !puzzleOpen && (
            <div className={`stage-toast ${localToast.kind}`} role="status">
              <span>{localToast.text}</span>
              <button type="button" className="stage-toast-close" aria-label={say("Fermer la notification")} onClick={() => setLocalToast(null)}>{"×"}</button>
            </div>
          )}
          {!errorMessage && !localToast && activeToast && !current && !puzzleOpen && (
            <div className={`stage-toast ${activeToast.kind}`} role="status">
              <span>{activeToast.text}</span>
              <button type="button" className="stage-toast-close" aria-label={say("Fermer la notification")} onClick={() => setDismissedEventIdx(activeToast.idx)}>{"×"}</button>
            </div>
          )}
        </div>

        {/* Dedicated Conversation Interface */}
        <DialogueOverlay
          message={current}
          isOpen={current !== null}
          onClose={advance}
          onDismissAll={dismissAll}
          queueIndex={queueIndex}
          queueTotal={queueTotal}
          quickActions={quickActions}
          quickActionsHint={shareHint}
          decision={decision ? {
            prompt: say("{name} attend votre réponse à son offre de coopération :", { name: FIRST_NAME[decision.from as CharacterId] ?? decision.from, you }),
            onAccept: () => void answerDecision(true),
            onRefuse: () => void answerDecision(false),
          } : null}
        />

        {/* Dedicated Floor 3 Interactive Puzzle Modal */}
        {puzzleOpen && !f3.finished && (
          <div
            className="puzzle-backdrop"
            role="dialog"
            aria-modal="true"
            aria-label={say("L’énigme des quatre symboles")}
            onPointerDown={(e) => e.stopPropagation()}
            onMouseDown={(e) => e.stopPropagation()}
          >
            <div className="puzzle-card" data-testid="f3-puzzle">
              <div className="puzzle-card-header">
                <h2>{say("L’énigme de la porte — ranger quatre symboles")}</h2>
                <button type="button" className="btn-ghost btn-sm" onClick={() => setPuzzleOpen(false)}>
                  {say("Fermer")} {"×"}
                </button>
              </div>

              <div className="puzzle-meta-row">
                <span className={`puzzle-meta-chip ${wrongAttempts > 0 ? "warn" : ""}`}>
                  {say("Essais faux : {count} sur 3", { count: wrongAttempts })}
                </span>
                <span className="puzzle-meta-chip">
                  {say("Indices reçus : {count}", { count: receivedClues.length })}
                </span>
              </div>

              <div className="puzzle-body-grid">
                <div className="puzzle-main-col">
                  <div className="puzzle-slots" aria-label={say("Ordre choisi")}>
                    {[0, 1, 2, 3].map((i) => {
                      const sym = selected[i];
                      return (
                        <button
                          key={i}
                          type="button"
                          className={`puzzle-slot ${sym ? "filled" : ""}`}
                          disabled={!sym}
                          onClick={() => removeSlot(i)}
                          aria-label={sym ? say("Retirer le symbole {symbol} de la position {position}", { symbol: symbolLabel(sym), position: i + 1 }) : say("Position {position} vide", { position: i + 1 })}
                        >
                          <span className="puzzle-slot-num">{say("Position {position}", { position: i + 1 })}</span>
                          <span className="puzzle-slot-sym">{sym ?? "—"}</span>
                        </button>
                      );
                    })}
                  </div>

                  <div className="puzzle-grid" aria-label={say("Symboles")}>
                    {PUZZLE_SYMBOLS.map((sym) => (
                      <button
                        key={sym}
                        type="button"
                        className={`symbol-btn ${selected.includes(sym) ? "active" : ""}`}
                        disabled={selected.length >= 4}
                        aria-pressed={selected.includes(sym)}
                        onClick={() => toggleSymbol(sym)}
                      >
                        <span className="symbol-glyph">{sym}</span>
                        <span className="symbol-name">{symbolLabel(sym)}</span>
                      </button>
                    ))}
                  </div>
                </div>

                <div className="puzzle-side-col">
                  {/* Clue Notebook */}
                  <div className="clue-notebook" data-testid="f3-clue-notebook">
                    <div className="clue-notebook-title">{say("Carnet d’indices :")}</div>
                    {ownClue && (
                      <div className="clue-entry">
                        <strong>{say("Votre indice :")}</strong> {ownClue}
                      </div>
                    )}
                    {publicClues.map((cl, i) => (
                      <div key={i} className="clue-entry">
                        <strong>{say("Information publique :")}</strong> {say(cl)}
                      </div>
                    ))}
                    {receivedClues.map((cl) => (
                      <div key={cl.from} className="clue-entry">
                        <strong>{say("De {name} :", { name: FIRST_NAME[cl.from as CharacterId] ?? cl.from })}</strong> {say(cl.text)}
                      </div>
                    ))}
                    {state.player_private_note && (
                      <div className="clue-entry clue-history-note">
                        <strong>{say("Votre note (étages 1–2) :")}</strong> {say(state.player_private_note)}
                      </div>
                    )}
                  </div>

                  {attemptsHistory.length > 0 && (
                    <div className="attempts-log" data-testid="f3-attempts-log">
                      <div className="clue-notebook-title">{say("Historique des essais :")}</div>
                      {attemptsHistory.map((att, idx) => (
                        <div key={idx} className="attempt-row">
                          <span className="attempt-guess">{att.guess.join(" ")}</span>
                          <span className="attempt-fb">
                            {say("Bien placés :")} <strong>{att.exact}</strong> · {say("Mal placés :")} <strong>{att.misplaced}</strong>
                          </span>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </div>

              <div className="puzzle-actions">
                <div className="puzzle-actions-left">
                  <button type="button" className="btn-secondary btn-sm" disabled={selected.length === 0} onClick={() => setSelected([])}>
                    {say("Effacer le choix")}
                  </button>
                  <button type="button" className="btn-ghost btn-sm" onClick={() => setPuzzleOpen(false)}>
                    {say("Annuler")}
                  </button>
                </div>
                <button
                  type="button"
                  className="btn-primary"
                  data-testid="f3-submit-puzzle"
                  disabled={selected.length !== 4 || busy}
                  onClick={submitPuzzle}
                >
                  {say("Proposer la solution ({count} sur 4)", { count: selected.length })}
                </button>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* 3. Bottom Command Dock */}
      {f3.finished ? (
        <footer className="outcome-dock" data-testid="f3-outcome">
          <div className="outcome-dock-text">
            <h2 className="outcome-dock-title">
              {f3.success
                ? say("La porte est ouverte ! Vous avez réussi l’étage 3.")
                : f3.eliminated_id === state.player_role
                  ? say("Le temps est écoulé et vous êtes éliminé[you:|e] : la partie est terminée.", { you })
                  : say("Le temps est écoulé sans que la porte s’ouvre.")}
            </h2>
            <p className="outcome-dock-desc">
              {f3.success
                ? f3.solver_id
                  ? say("L’ordre a été trouvé par {name} (+3 CR).", { name: FIRST_NAME[f3.solver_id as CharacterId] ?? f3.solver_id })
                  : say("Deux personnes ont coopéré au même tour, et la porte s’est ouverte.")
                : say("Le moins coopératif a été éliminé : {name}.", { name: FIRST_NAME[(f3.eliminated_id ?? "") as CharacterId] ?? "" })}
            </p>
          </div>
          {onContinue && (
            <button type="button" className="btn-primary" onClick={onContinue}>
              {say("Passer à l’étage 4")}
            </button>
          )}
          {onQuit && !f3.success && f3.eliminated_id === state.player_role && (
            <button type="button" className="btn-primary" onClick={onQuit} data-testid="f3-new-game">
              {say("Nouvelle partie")}
            </button>
          )}
        </footer>
      ) : (
        <footer className="dock-wrapper" aria-label={say("Panneau d’actions")}>
          {/* Mobile section tabs (hidden on desktop) */}
          <div className="mobile-dock-tabs" role="tablist">
            <button type="button" role="tab" aria-selected={mobileTab === "decision"} className={mobileTab === "decision" ? "active" : ""} onClick={() => setMobileTab("decision")}>{say("Décision")}</button>
            <button type="button" role="tab" aria-selected={mobileTab === "chars"} className={mobileTab === "chars" ? "active" : ""} onClick={() => setMobileTab("chars")}>{say("Personnages")}</button>
            <button type="button" role="tab" aria-selected={mobileTab === "puzzle"} className={mobileTab === "puzzle" ? "active" : ""} onClick={() => setMobileTab("puzzle")}>{say("Énigme")}</button>
          </div>

          <div className="command-dock floor3-dock" data-mobile-tab={mobileTab}>
            {/* Area A: Turn action & commitments */}
            <div className="dock-card dock-pane-decision" data-testid="f3-choices">
              <h3 className="dock-card-title">
                <span>{say("Votre décision pour ce tour")}</span>
                <span className="dock-card-subtitle">{say("Déplacez votre personnage avec les flèches ou au toucher")}</span>
              </h3>
              <div className="choice-row">
                {(["cooperate", "keep_reward", "abstain"] as const).map((c) => (
                  <button
                    key={c}
                    type="button"
                    className={`choice-btn ${choice === c ? "selected" : ""}`}
                    aria-pressed={choice === c}
                    onClick={() => setChoice(c)}
                  >
                    {choiceLabel(c)}
                  </button>
                ))}
              </div>
              <div className="pledge-row" data-testid="f3-pledges">
                <span className="dock-card-subtitle">{say("Engagement pour le tour suivant :")}</span>
                <select
                  className="pledge-select"
                  value={effectivePledgeTarget}
                  onChange={(e) => setPledgeTarget(e.target.value)}
                  aria-label={say("Choisir le personnage envers qui s’engager")}
                >
                  {others.map((g) => (
                    <option key={g.id} value={g.id}>{characterName(g.id)}</option>
                  ))}
                </select>
                <button type="button" className="btn-secondary btn-sm" onClick={addPledge}>
                  {say("Ajouter un engagement")}
                </button>
                <button
                  type="button"
                  className="btn-primary btn-sm"
                  data-testid="f3-confirm-turn"
                  disabled={busy}
                  onClick={confirmTurn}
                >
                  {say("Confirmer le tour")}
                </button>
              </div>
              {pledges.length > 0 && (
                <div className="chip-list">
                  {pledges.map((p) => {
                    const target = p.beneficiary ?? "";
                    return (
                      <span key={target} className="action-chip">
                        <span>{say("Engagement envers {name} (tour suivant)", { name: FIRST_NAME[target as CharacterId] ?? target })}</span>
                        <button type="button" aria-label={say("Annuler l’engagement envers {name}", { name: FIRST_NAME[target as CharacterId] ?? target })} onClick={() => removePledge(target)}>{"×"}</button>
                      </span>
                    );
                  })}
                </div>
              )}
            </div>

            {/* Area B: Character interaction selector */}
            <div className="dock-card dock-pane-chars" data-testid="f3-characters">
              <h3 className="dock-card-title">
                <span>{say("Parler aux personnages")}</span>
                <span className="dock-card-subtitle">{say("Partagez votre indice puis demandez le leur, ou négociez")}</span>
              </h3>
              <div className="char-list">
                {others.map((g) => {
                  const imp = me?.impressions?.[g.id] ?? "NEUTRAL";
                  return (
                    <button
                      key={g.id}
                      type="button"
                      className="char-chip"
                      disabled={busy}
                      onClick={() => void talkTo(g.id)}
                    >
                      <img src={portraitPath(g.id, "neutre")} alt={characterName(g.id)} width={28} height={28} />
                      <span className="char-chip-meta">
                        <span className="char-chip-name">{characterName(g.id)}</span>
                        <span className={`char-chip-imp ${impressionClass(imp)}`}>{impressionLabel(imp)}</span>
                      </span>
                    </button>
                  );
                })}
              </div>
            </div>

            {/* Area C: Dedicated Floor 3 Puzzle trigger */}
            <div className="dock-card dock-pane-puzzle">
              <h3 className="dock-card-title">
                <span>{say("L’énigme des quatre symboles")}</span>
                <span className="dock-card-subtitle">{say("Erreurs : {errors} sur 3 · indices : {clues}", { errors: wrongAttempts, clues: receivedClues.length })}</span>
              </h3>
              <div className="puzzle-dock-row">
                <div className="puzzle-mini-slots" aria-hidden>
                  {[0, 1, 2, 3].map((i) => (
                    <span key={i} className={`puzzle-mini-slot ${selected[i] ? "filled" : ""}`}>
                      {selected[i] ?? "?"}
                    </span>
                  ))}
                </div>
                <button
                  type="button"
                  className="btn-primary btn-sm"
                  data-testid="f3-open-puzzle"
                  disabled={busy}
                  onClick={() => { dismissAll(); setPuzzleOpen(true); }}
                >
                  {say("Ouvrir l’énigme")}
                </button>
              </div>
              <span className="dock-card-subtitle">
                {say("Ouvrez l’énigme pour voir les indices, l’historique des essais et proposer la solution.")}
              </span>
            </div>
          </div>
        </footer>
      )}
    </section>
  );
}
