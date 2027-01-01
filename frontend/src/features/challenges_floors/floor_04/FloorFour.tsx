import "../social/social.css";
import { useCallback, useEffect, useMemo, useState } from "react";
import { say, tr, useLanguage } from "../shared/language";
import { FIRST_NAME, type CharacterId } from "../shared/types";
import type { PublicState, TalkReply } from "../social/types";
import { DialogueOverlay, type IncomingMessage } from "../social/DialogueOverlay";
import { Hud } from "../social/Hud";
import {
  characterName,
  clearanceLabel,
  impressionLabel,
  itemLabel,
  portraitPath,
  publicFactLabel,
} from "../social/labels";
import MapScene from "../social/MapScene";

export interface Floor4PanelProps {
  state: PublicState;
  busy?: boolean;
  errorMessage?: string | null;
  onClearError?: () => void;
  onStateUpdate?: (next: PublicState) => void;
  talk: (target: string, answer?: boolean, topic?: string) => Promise<TalkReply>;
  onSubmit: (actions: Array<Record<string, unknown>>, destination?: [number, number] | null) => void;
  /** Leaves the finished game (new game). */
  onQuit?: () => void;
  /** Goes up to floor 5, once the server allows it (`can_continue`). */
  onContinue?: () => void;
}

function impressionClass(code: string): string {
  if (code === "ALLY") return "ally";
  if (code === "WARY") return "wary";
  if (code === "HOSTILE") return "hostile";
  return "";
}

function actionChipLabel(a: Record<string, unknown>): string {
  const kind = String(a.action ?? "");
  if (kind === "buy") return say("Achat : {item}", { item: itemLabel(String(a.item_id ?? "")) });
  if (kind === "deposit_energy") return say("Déposer une cellule d’énergie");
  if (kind === "use_repair_kit") return say("Utiliser un kit de réparation");
  if (kind === "inspect_document") return say("Examiner le document certifié");
  if (kind === "pledge_deposit") return say("Promesse de dépôt ({name})", { name: characterName(String(a.beneficiary ?? "")) });
  return say("Attendre");
}

function getLatestFloor4Notice(
  events: Array<Record<string, unknown>>,
  deposited: number,
  required: number,
): { idx: number; kind: "success" | "error"; text: string } | null {
  for (let i = events.length - 1; i >= 0; i -= 1) {
    const ev = events[i];
    const t = String(ev.type ?? "");
    if (t === "FLOOR4_REACTOR_FULL") {
      return { idx: i, kind: "success", text: say("Le réacteur est plein ! Tous les survivants sont prêts pour l’étage 5.") };
    }
    if (t === "PROTECTION_TOKEN_USED") {
      return { idx: i, kind: "success", text: say("Le badge de protection a protégé {name} de la perte d’intégrité.", { name: FIRST_NAME[String(ev.actor ?? "") as CharacterId] ?? "" }) };
    }
    if (t === "FLOOR4_EMERGENCY_EXIT") {
      return { idx: i, kind: "error", text: say("Le temps est écoulé avant que le réacteur soit plein : la sortie d’urgence s’active.") };
    }
    if (t === "ENERGY_DEPOSITED") {
      return { idx: i, kind: "success", text: say("Cellule d’énergie déposée ({done} sur {total}).", { done: Number(ev.total_deposited ?? deposited), total: required }) };
    }
    if (t === "REPAIR_KIT_USED") {
      return { idx: i, kind: "success", text: say("Kit de réparation utilisé — il ne faut plus que {count} cellules.", { count: Number(ev.effective_required ?? required) }) };
    }
    if (t === "DEPOSIT_PLEDGE_BROKEN") {
      return { idx: i, kind: "error", text: say("{name} n’a pas tenu sa promesse de dépôt.", { name: FIRST_NAME[String(ev.actor ?? "") as CharacterId] ?? "" }) };
    }
    if (t === "DEPOSIT_PLEDGE_KEPT") {
      return { idx: i, kind: "success", text: say("{name} a tenu sa promesse de dépôt.", { name: FIRST_NAME[String(ev.actor ?? "") as CharacterId] ?? "" }) };
    }
  }
  return null;
}

function triggerMoveKey(code: string, down: boolean) {
  window.dispatchEvent(new KeyboardEvent(down ? "keydown" : "keyup", { code }));
}

export function FloorFour({
  state,
  busy,
  errorMessage,
  onClearError,
  onStateUpdate,
  talk: talkProp,
  onSubmit,
  onQuit,
  onContinue,
}: Floor4PanelProps) {
  useLanguage(); // re-render when the player changes the language
  const [humanTile, setHumanTile] = useState<[number, number] | null>(null);
  const [queue, setQueue] = useState<IncomingMessage[]>([]);
  const [queueTotal, setQueueTotal] = useState(0);
  const [decision, setDecision] = useState<{ from: string } | null>(null);
  const [actions, setActions] = useState<Array<Record<string, unknown>>>([]);
  const [pledgeTarget, setPledgeTarget] = useState(() =>
    state.group.find((g) => g.id !== state.player_role && !g.eliminated)?.id ?? "",
  );
  const [docOpen, setDocOpen] = useState(false);
  const [mobileTab, setMobileTab] = useState<"market" | "inventory" | "chars">("market");
  const [localToast, setLocalToast] = useState<{ kind: "success" | "error"; text: string } | null>(null);
  const [dismissedEventIdx, setDismissedEventIdx] = useState(-1);

  const f4 = state.floor4;
  const maxTurns = f4.max_turns || 8;
  const required = f4.required ?? 3;
  const me = state.group.find((g) => g.is_player);
  const others = useMemo(
    () => state.group.filter((g) => g.id !== state.player_role && !g.eliminated),
    [state.group, state.player_role],
  );
  const meCells = me ? (me.energy_cells[me.id] ?? 0) : 0;

  // Never select the player or an eliminated role as a pledge target.
  const effectivePledgeTarget = others.some((g) => g.id === pledgeTarget)
    ? pledgeTarget
    : others[0]?.id ?? "";

  const pendingBuyCost = useMemo(() => {
    let total = 0;
    for (const a of actions) {
      if (a.action === "buy") {
        const itemId = String(a.item_id ?? "");
        total += (f4.prices?.[itemId] ?? 0) * Number(a.amount ?? 1);
      }
    }
    return total;
  }, [actions, f4.prices]);

  const remainingCredits = Math.max(0, (me?.credits ?? 0) - pendingBuyCost);
  const pendingBuyCount = (itemId: string) =>
    actions.filter((a) => a.action === "buy" && a.item_id === itemId).length;
  const pendingDepositCount = actions.filter((a) => a.action === "deposit_energy").length;
  const pendingRepairCount = actions.filter((a) => a.action === "use_repair_kit").length;

  const latestNotice = getLatestFloor4Notice(state.events, f4.deposited, required);

  // Sequential introduction on floor entry (once per session).
  useEffect(() => {
    if (f4.turn !== 0) return;
    try {
      if (localStorage.getItem("axiome-intro4-" + state.session_id)) return;
    } catch { /* storage unavailable */ }
    const intro: IncomingMessage[] = [
      {
        speaker: characterName("system"),
        speakerId: "system",
        type: "system",
        text: tr("{name}, voici le marché. Il faut déposer {cells} cellules d’énergie dans le réacteur avant la fin des {turns} tours — les kits de réparation réduisent ce nombre.", { name: FIRST_NAME[state.player_role as CharacterId] ?? state.player_role, cells: required, turns: maxTurns }),
      },
      {
        speaker: characterName("system"),
        speakerId: "system",
        type: "system",
        text: "Chacun garde ses ressources et ses objets pour soi. Réfléchissez avant de dépenser ou de promettre.",
      },
    ];
    const id = window.setTimeout(() => {
      try { localStorage.setItem("axiome-intro4-" + state.session_id, "1"); } catch { /* ignore */ }
      setQueue(intro);
      setQueueTotal(intro.length);
    }, 50);
    return () => window.clearTimeout(id);
  }, [f4.turn, state.session_id, state.player_role, required, maxTurns, others]);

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
      if (next.length === 0) setQueueTotal(0);
      return next;
    });
  }, []);

  const dismissAll = useCallback(() => {
    setQueue([]);
    setQueueTotal(0);
    setDecision(null);
  }, []);

  const talkTo = useCallback(async (id: string) => {
    if (busy || f4.finished || decision || docOpen || !others.some((g) => g.id === id)) return;
    try {
      const talk = talkProp;
      const r = await talk(id);
      if (r.projection) onStateUpdate?.(r.projection);
      if (r.decision) setDecision({ from: id });
      enqueue([{
        speaker: characterName(r.message.speakerId),
        speakerId: r.message.speakerId,
        type: r.message.type,
        text: r.message.text,
      }]);
    } catch {
      enqueue([{
        speaker: characterName("system"),
        speakerId: "system",
        type: "system",
        text: "Impossible de parler à ce personnage pour l’instant. Réessayez.",
      }]);
    }
  }, [f4.finished, decision, docOpen, enqueue, onStateUpdate, talkProp, busy, others]);

  const answerDecision = useCallback(async (yes: boolean) => {
    if (!decision) return;
    const from = decision.from;
    const fromName = FIRST_NAME[from as CharacterId] ?? from;
    setDecision(null);
    try {
      const talk = talkProp;
      const r = await talk(from, yes);
      if (r.projection) onStateUpdate?.(r.projection);
      // The server records the accepted deposit pledge itself; nothing to queue here.
      if (yes && r.pledge && r.pledge.action === "pledge_deposit") {
        setLocalToast({ kind: "success", text: say("Votre promesse de dépôt envers {name} est enregistrée.", { name: fromName }) });
      }
      const msgs: IncomingMessage[] = [
        {
          speaker: characterName(state.player_role),
          speakerId: state.player_role,
          type: "character",
          text: yes
            ? tr("D’accord, {name}, je promets de déposer.", { name: fromName })
            : tr("Non, je ne m’engage pas pour l’instant, {name}.", { name: fromName }),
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

  const addAction = (a: Record<string, unknown>) => setActions((q) => [...q, a]);
  const removeAction = (idx: number) => setActions((q) => q.filter((_, i) => i !== idx));

  const confirmTurn = () => {
    setLocalToast(null);
    onSubmit(actions.length ? actions : [{ action: "wait" }], humanTile);
    setActions([]);
  };

  const current = queue[0] ?? null;
  const queueIndex = queueTotal > 0 ? queueTotal - queue.length + 1 : 1;
  const activeToast = latestNotice && latestNotice.idx !== dismissedEventIdx ? latestNotice : null;
  const repairKitCount = Math.max(0, (me?.inventory?.repair_kit ?? 0) - pendingRepairCount);
  const docCount = me?.inventory?.confidential_document ?? 0;
  const tokenCount = me?.inventory?.protection_token ?? 0;
  const availableCells = Math.max(0, meCells - pendingDepositCount);
  const handoffChars = state.floor5_handoff?.characters ?? [];

  return (
    <section className="floor-shell-layout" data-testid="floor4-screen">
      {/* 1. HUD Area */}
      <Hud
        state={state}
        floorNumber={4}
        floorTitle={say("Le marché de l’énergie et le réacteur")}
        turn={Math.min(f4.turn + 1, maxTurns)}
        maxTurns={maxTurns}
        reactor={{ deposited: f4.deposited, required }}
      />

      {/* 2. Unobstructed Map Stage */}
      <div className="stage-area">
        <div
          className="map-interaction-layer"
          style={{ pointerEvents: docOpen ? "none" : "auto", position: "absolute", inset: 0 }}
        >
          <MapScene
            bg="/design/floor-04-map-trim.png"
            floor={4}
            humanId={state.player_role}
            positions={Object.fromEntries(state.group.map((g) => [g.id, g.pos]))}
            eliminated={Object.fromEntries(state.group.map((g) => [g.id, g.eliminated]))}
            onHumanTile={setHumanTile}
            onCharacterClick={(id) => void talkTo(id)}
          />
        </div>

        {/* Mobile touch D-pad */}
        {!docOpen && !current && !f4.finished && (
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
          {busy && <div className="stage-toast busy">{say("Le tour se joue, les autres décident…")}</div>}
          {errorMessage && (
            <div className="stage-toast error" role="alert">
              <span>{errorMessage}</span>
              {onClearError && (
                <button type="button" className="stage-toast-close" aria-label={say("Fermer")} onClick={onClearError}>{"×"}</button>
              )}
            </div>
          )}
          {!errorMessage && localToast && !docOpen && (
            <div className={`stage-toast ${localToast.kind}`} role="status">
              <span>{localToast.text}</span>
              <button type="button" className="stage-toast-close" aria-label={say("Fermer la notification")} onClick={() => setLocalToast(null)}>{"×"}</button>
            </div>
          )}
          {!errorMessage && !localToast && activeToast && !current && !docOpen && (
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
          decision={decision ? {
            prompt: say("{name} attend votre réponse à sa promesse de dépôt :", { name: FIRST_NAME[decision.from as CharacterId] ?? decision.from }),
            onAccept: () => void answerDecision(true),
            onRefuse: () => void answerDecision(false),
          } : null}
        />

        {/* Verified Public Document Modal */}
        {docOpen && (
          <div
            className="puzzle-backdrop"
            role="dialog"
            aria-modal="true"
            aria-label={say("Document public certifié")}
            onPointerDown={(e) => e.stopPropagation()}
            onMouseDown={(e) => e.stopPropagation()}
          >
            <div className="puzzle-card" data-testid="f4-doc-modal">
              <div className="puzzle-card-header">
                <h2>{say("Document public certifié")}</h2>
                <button type="button" className="btn-ghost btn-sm" onClick={() => setDocOpen(false)}>{say("Fermer")} {"×"}</button>
              </div>
              <p className="puzzle-instruction">
                {say("Ce document ne contient que les faits publiés officiellement (aucun secret des autres).")}
              </p>
              <div className="clue-notebook">
                <div className="clue-notebook-title">{say("Faits publics certifiés :")}</div>
                {(f4.verified_document?.public_facts ?? state.public_facts ?? []).length > 0 ? (
                  (f4.verified_document?.public_facts ?? state.public_facts ?? []).map((f, i) => (
                    <div key={i} className="clue-entry">• {publicFactLabel(f)}</div>
                  ))
                ) : (
                  <div className="clue-entry">{say("Aucun autre fait public enregistré.")}</div>
                )}
                <div className="clue-entry">
                  <strong>{say("État actuel du réacteur :")}</strong> {say("{done} cellules déposées sur {total}.", { done: f4.deposited, total: required })}
                </div>
              </div>
              <div className="puzzle-actions">
                <button type="button" className="btn-primary btn-sm" onClick={() => setDocOpen(false)}>{say("D’accord")}</button>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* 3. Separated Bottom Command Dock */}
      {f4.finished ? (
        <footer className="outcome-dock outcome-dock-tall" data-testid="f4-outcome">
          <div className="outcome-dock-text">
            <h2 className="outcome-dock-title">
              {f4.success
                ? say("Réussite : le réacteur est plein — les survivants montent à l’étage 5.")
                : say("Réacteur incomplet ({done} cellules déposées sur {total}).", { done: f4.deposited, total: required })}
            </h2>
            <p className="outcome-dock-desc">
              {f4.emergency_exit
                ? say("La sortie d’urgence s’est activée à la fin des tours (le badge de protection évite à son porteur de perdre 20 d’intégrité).")
                : say("Le passage vers l’étage 5 est assuré.")}
            </p>
          </div>
          {handoffChars.length > 0 && (
            <div className="clearance-grid">
              {handoffChars.map((hc) => (
                <div key={hc.id} className={`clearance-chip ${hc.cleared === false ? "clearance-failed" : "clearance-passed"}`}>
                  <strong>{characterName(hc.id)}</strong>
                  <span>{say("{count} CR", { count: hc.credits })} · {hc.integrity}/100</span>
                  <span className="clearance-via">{clearanceLabel(hc.cleared_via)}</span>
                </div>
              ))}
            </div>
          )}
          {onContinue && (
            <button type="button" className="btn-primary" onClick={onContinue} data-testid="f4-continue">
              {say("Monter à l’étage 5")}
            </button>
          )}
          {onQuit && (
            <button type="button" className="btn-primary" onClick={onQuit} data-testid="f4-new-game">
              {say("Nouvelle partie")}
            </button>
          )}
        </footer>
      ) : (
        <footer className="dock-wrapper" aria-label={say("Panneau du marché et de l’inventaire")}>
          <div className="mobile-dock-tabs" role="tablist">
            <button type="button" role="tab" aria-selected={mobileTab === "market"} className={mobileTab === "market" ? "active" : ""} onClick={() => setMobileTab("market")}>{say("Marché")}</button>
            <button type="button" role="tab" aria-selected={mobileTab === "inventory"} className={mobileTab === "inventory" ? "active" : ""} onClick={() => setMobileTab("inventory")}>{say("Inventaire")}</button>
            <button type="button" role="tab" aria-selected={mobileTab === "chars"} className={mobileTab === "chars" ? "active" : ""} onClick={() => setMobileTab("chars")}>{say("Personnages")}</button>
          </div>

          <div className="command-dock floor4-dock" data-mobile-tab={mobileTab}>
            {/* Area A: Market */}
            <div className="dock-card dock-pane-market" data-testid="f4-market">
              <h3 className="dock-card-title">
                <span>{say("Marché")}</span>
                <span className="dock-card-subtitle">{say("Crédits disponibles : {credits} CR · déposé {done} sur {total}", { credits: remainingCredits, done: f4.deposited, total: required })}</span>
              </h3>
              <div className="market-grid">
                {Object.entries(f4.prices ?? {}).map(([itemId, price]) => {
                  const stock = Math.max(0, (f4.stock?.[itemId] ?? 0) - pendingBuyCount(itemId));
                  const afford = remainingCredits >= price;
                  const inStock = stock >= 1;
                  const reason = !inStock ? say("Épuisé") : !afford ? say("Crédits insuffisants") : say("Acheter");
                  return (
                    <div key={itemId} className="market-item">
                      <div>
                        <div className="market-item-name">{itemLabel(itemId)}</div>
                        <div className="market-item-meta">{say("{price} CR · en stock : {stock}", { price, stock })}</div>
                      </div>
                      <button
                        type="button"
                        className="btn-secondary btn-sm"
                        disabled={!afford || !inStock || busy}
                        onClick={() => addAction({ action: "buy", item_id: itemId, amount: 1 })}
                      >
                        {reason}
                      </button>
                    </div>
                  );
                })}
              </div>
            </div>

            {/* Area B: Inventory & Reactor */}
            <div className="dock-card dock-pane-inventory" data-testid="f4-inventory">
              <h3 className="dock-card-title">
                <span>{say("Inventaire et réacteur")}</span>
                <span className="reactor-slots" aria-label={say("Réacteur : {done} sur {total}", { done: f4.deposited, total: required })}>
                  {Array.from({ length: required }).map((_, i) => (
                    <span key={i} className={`reactor-slot ${i < f4.deposited ? "filled" : ""}`} />
                  ))}
                </span>
              </h3>
              <div className="inv-summary">
                <span className="inv-pill">{say("Cellules d’énergie : {count}", { count: meCells })}</span>
                {(me?.inventory?.repair_kit ?? 0) > 0 && (
                  <span className="inv-pill">{say("Kits de réparation : {count}", { count: me?.inventory?.repair_kit ?? 0 })}</span>
                )}
                {docCount > 0 && (
                  <span className="inv-pill">{say("Documents certifiés : {count}", { count: docCount })}</span>
                )}
                {tokenCount > 0 && (
                  <span className="inv-pill inv-pill-shield">{say("Badge de protection : {count} (évite −20 d’intégrité)", { count: tokenCount })}</span>
                )}
              </div>
              <div className="contextual-actions">
                {availableCells > 0 && f4.deposited < required && (
                  <button
                    type="button"
                    className="btn-primary btn-sm"
                    disabled={busy}
                    onClick={() => addAction({ action: "deposit_energy", amount: 1 })}
                  >
                    {say("Déposer une cellule d’énergie")}
                  </button>
                )}
                {repairKitCount > 0 && (
                  <button
                    type="button"
                    className="btn-secondary btn-sm"
                    disabled={busy}
                    onClick={() => addAction({ action: "use_repair_kit", amount: 1 })}
                  >
                    {say("Utiliser un kit de réparation")}
                  </button>
                )}
                {docCount > 0 && (
                  <button
                    type="button"
                    className="btn-secondary btn-sm"
                    data-testid="f4-open-doc"
                    onClick={() => setDocOpen(true)}
                  >
                    {say("Voir le document certifié")}
                  </button>
                )}
              </div>
              <div className="pledge-row">
                <select
                  className="pledge-select"
                  value={effectivePledgeTarget}
                  onChange={(e) => setPledgeTarget(e.target.value)}
                  aria-label={say("Choisir envers qui promettre")}
                >
                  {others.map((g) => (
                    <option key={g.id} value={g.id}>{characterName(g.id)}</option>
                  ))}
                </select>
                <button
                  type="button"
                  className="btn-secondary btn-sm"
                  disabled={busy || !effectivePledgeTarget}
                  onClick={() => addAction({ action: "pledge_deposit", amount: 1, beneficiary: effectivePledgeTarget })}
                >
                  {say("Promettre un dépôt")}
                </button>
              </div>
            </div>

            {/* Area C: Characters & Turn confirmation */}
            <div className="dock-card dock-pane-chars" data-testid="f4-characters">
              <h3 className="dock-card-title">
                <span>{say("Personnages et tour")}</span>
                <span className="dock-card-subtitle">{say("Choisissez un personnage à qui parler")}</span>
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
              {actions.length > 0 && (
                <div className="chip-list">
                  {actions.map((a, i) => (
                    <span key={`${String(a.action)}-${i}`} className="action-chip">
                      <span>{actionChipLabel(a)}</span>
                      <button type="button" aria-label={say("Retirer l’action")} onClick={() => removeAction(i)}>{"×"}</button>
                    </span>
                  ))}
                </div>
              )}
              <div className="dock-confirm-row">
                <span className="dock-card-subtitle">
                  {actions.length === 0 ? say("Aucune action (attendre)") : say("[count=1:{count} action choisie|{count} actions choisies]", { count: actions.length })}
                </span>
                <button
                  type="button"
                  className="btn-primary btn-sm"
                  data-testid="f4-confirm-turn"
                  disabled={busy}
                  onClick={confirmTurn}
                >
                  {say("Confirmer le tour")}
                </button>
              </div>
            </div>
          </div>
        </footer>
      )}
    </section>
  );
}
