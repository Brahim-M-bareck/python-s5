import "../social/social.css";
import { useCallback, useEffect, useMemo, useState } from "react";
import { panelText, type PublicState, type TalkReply } from "../social/types";
import { DialogueOverlay, type IncomingMessage } from "../social/DialogueOverlay";
import { Hud } from "../social/Hud";
import {
  characterName,
  clearanceLabel,
  impressionLabel,
  itemLabel,
  portraitPath,
  publicFactLabel,
  waitingVerb,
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
  /** Leaves the finished game: floor 5 is not playable yet. */
  onQuit?: () => void;
}

function impressionClass(code: string): string {
  if (code === "ALLY") return "ally";
  if (code === "WARY") return "wary";
  if (code === "HOSTILE") return "hostile";
  return "";
}

function actionChipLabel(a: Record<string, unknown>): string {
  const kind = String(a.action ?? "");
  if (kind === "buy") return `شراء: ${itemLabel(String(a.item_id ?? ""))}`;
  if (kind === "deposit_energy") return "إيداع خلية طاقة";
  if (kind === "use_repair_kit") return "استخدام مجموعة إصلاح";
  if (kind === "inspect_document") return "فحص الوثيقة الموثّقة";
  if (kind === "pledge_deposit") return `تعهّد إيداع (${characterName(String(a.beneficiary ?? ""))})`;
  return "انتظار";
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
      return { idx: i, kind: "success", text: "اكتمل شحن المفاعل! جميع الناجين مستعدون للطابق الخامس." };
    }
    if (t === "PROTECTION_TOKEN_USED") {
      return { idx: i, kind: "success", text: `استُخدمت شارة الحماية لحماية ${characterName(String(ev.actor ?? ""))} من عقوبة السلامة.` };
    }
    if (t === "FLOOR4_EMERGENCY_EXIT") {
      return { idx: i, kind: "error", text: "انتهى الوقت قبل امتلاء المفاعل: تم تفعيل الخروج الطارئ." };
    }
    if (t === "ENERGY_DEPOSITED") {
      return { idx: i, kind: "success", text: `تم إيداع خلية طاقة (${Number(ev.total_deposited ?? deposited)} من ${required}).` };
    }
    if (t === "REPAIR_KIT_USED") {
      return { idx: i, kind: "success", text: `تم استخدام مجموعة إصلاح — العدد المطلوب أصبح ${Number(ev.effective_required ?? required)}.` };
    }
    if (t === "DEPOSIT_PLEDGE_BROKEN") {
      return { idx: i, kind: "error", text: `تم الإخلال بتعهّد إيداع من ${characterName(String(ev.actor ?? ""))}.` };
    }
    if (t === "DEPOSIT_PLEDGE_KEPT") {
      return { idx: i, kind: "success", text: `أوفى ${characterName(String(ev.actor ?? ""))} بتعهّد الإيداع.` };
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
}: Floor4PanelProps) {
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
        text: `يا ${characterName(state.player_role)}، هذا هو السوق. علينا إيداع ${required} خلايا طاقة في المفاعل قبل نهاية ${maxTurns} أدوار — ومجموعات الإصلاح تخفّض العدد المطلوب.`,
      },
      {
        speaker: characterName("system"),
        speakerId: "system",
        type: "system",
        text: "كل منافس يحتفظ بموارده وعناصره لنفسه. فكّر جيداً قبل الإنفاق أو التعهد.",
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
        text: panelText(r.message.text),
      }]);
    } catch {
      enqueue([{
        speaker: characterName("system"),
        speakerId: "system",
        type: "system",
        text: "تعذّر التواصل مع الشخصية الآن. حاول مرة أخرى.",
      }]);
    }
  }, [f4.finished, decision, docOpen, enqueue, onStateUpdate, talkProp, busy, others]);

  const answerDecision = useCallback(async (yes: boolean) => {
    if (!decision) return;
    const from = decision.from;
    const fromName = characterName(from);
    setDecision(null);
    try {
      const talk = talkProp;
      const r = await talk(from, yes);
      if (r.projection) onStateUpdate?.(r.projection);
      // Queue the returned deposit pledge when the player accepts.
      if (yes && r.pledge && r.pledge.action === "pledge_deposit") {
        setActions((prev) => [...prev, r.pledge as Record<string, unknown>]);
        setLocalToast({ kind: "success", text: `تم إضافة تعهّد إيداع مع ${fromName} إلى إجراءات هذا الدور.` });
      }
      const msgs: IncomingMessage[] = [
        {
          speaker: characterName(state.player_role),
          speakerId: state.player_role,
          type: "character",
          text: yes ? `موافق، سأتعهّد بالإيداع مع ${fromName}.` : `لا، لن ألتزم بذلك مع ${fromName} حالياً.`,
        },
        {
          speaker: characterName(r.message.speakerId),
          speakerId: r.message.speakerId,
          type: r.message.type,
          text: panelText(r.message.text),
        },
      ];
      setQueue(msgs);
      setQueueTotal(msgs.length);
    } catch {
      enqueue([{
        speaker: characterName("system"),
        speakerId: "system",
        type: "system",
        text: "تعذّر تسجيل ردك الآن. حاول مرة أخرى.",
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
    <section className="floor-shell-layout" dir="rtl" data-testid="floor4-screen">
      {/* 1. HUD Area */}
      <Hud
        state={state}
        floorNumber={4}
        floorTitle="سوق الطاقة والمفاعل"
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
          <div className="mobile-dpad" dir="ltr" aria-label="أزرار الحركة باللمس">
            <button type="button" className="dpad-btn dpad-up" aria-label="أعلى"
              onPointerDown={() => triggerMoveKey("ArrowUp", true)} onPointerUp={() => triggerMoveKey("ArrowUp", false)} onPointerCancel={() => triggerMoveKey("ArrowUp", false)}>▲</button>
            <button type="button" className="dpad-btn dpad-left" aria-label="يسار"
              onPointerDown={() => triggerMoveKey("ArrowLeft", true)} onPointerUp={() => triggerMoveKey("ArrowLeft", false)} onPointerCancel={() => triggerMoveKey("ArrowLeft", false)}>◀</button>
            <button type="button" className="dpad-btn dpad-right" aria-label="يمين"
              onPointerDown={() => triggerMoveKey("ArrowRight", true)} onPointerUp={() => triggerMoveKey("ArrowRight", false)} onPointerCancel={() => triggerMoveKey("ArrowRight", false)}>▶</button>
            <button type="button" className="dpad-btn dpad-down" aria-label="أسفل"
              onPointerDown={() => triggerMoveKey("ArrowDown", true)} onPointerUp={() => triggerMoveKey("ArrowDown", false)} onPointerCancel={() => triggerMoveKey("ArrowDown", false)}>▼</button>
          </div>
        )}

        {/* Notifications */}
        <div className="stage-toast-stack" aria-live="polite">
          {busy && <div className="stage-toast busy">جارٍ تنفيذ الدور وحساب قرارات المنافسين…</div>}
          {errorMessage && (
            <div className="stage-toast error" role="alert">
              <span>{errorMessage}</span>
              {onClearError && (
                <button type="button" className="stage-toast-close" aria-label="إغلاق" onClick={onClearError}>{"×"}</button>
              )}
            </div>
          )}
          {!errorMessage && localToast && !docOpen && (
            <div className={`stage-toast ${localToast.kind}`} role="status">
              <span>{localToast.text}</span>
              <button type="button" className="stage-toast-close" aria-label="إغلاق الإشعار" onClick={() => setLocalToast(null)}>{"×"}</button>
            </div>
          )}
          {!errorMessage && !localToast && activeToast && !current && !docOpen && (
            <div className={`stage-toast ${activeToast.kind}`} role="status">
              <span>{activeToast.text}</span>
              <button type="button" className="stage-toast-close" aria-label="إغلاق الإشعار" onClick={() => setDismissedEventIdx(activeToast.idx)}>{"×"}</button>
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
            prompt: `${characterName(decision.from)} ${waitingVerb(decision.from)} ردّك على تعهّد الإيداع:`,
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
            aria-label="الوثيقة العامة الموثّقة"
            onPointerDown={(e) => e.stopPropagation()}
            onMouseDown={(e) => e.stopPropagation()}
          >
            <div className="puzzle-card" data-testid="f4-doc-modal">
              <div className="puzzle-card-header">
                <h2>وثيقة عامة موثّقة</h2>
                <button type="button" className="btn-ghost btn-sm" onClick={() => setDocOpen(false)}>إغلاق {"×"}</button>
              </div>
              <p className="puzzle-instruction">
                تحتوي هذه الوثيقة على الحقائق المنشورة رسمياً فقط (دون كشف أسرار المنافسين).
              </p>
              <div className="clue-notebook">
                <div className="clue-notebook-title">الحقائق العامة الموثّقة:</div>
                {(f4.verified_document?.public_facts ?? state.public_facts ?? []).length > 0 ? (
                  (f4.verified_document?.public_facts ?? state.public_facts ?? []).map((f, i) => (
                    <div key={i} className="clue-entry">• {publicFactLabel(f)}</div>
                  ))
                ) : (
                  <div className="clue-entry">لا توجد حقائق عامة إضافية مسجّلة.</div>
                )}
                <div className="clue-entry">
                  <strong>حالة المفاعل الحالية:</strong> {f4.deposited} من {required} خلايا مودَعة.
                </div>
              </div>
              <div className="puzzle-actions">
                <button type="button" className="btn-primary btn-sm" onClick={() => setDocOpen(false)}>حسناً</button>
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
                ? "نجاح: المفاعل مكتمل — يصعد الناجون إلى الطابق الخامس."
                : `المفاعل غير مكتمل (${f4.deposited} من ${required} خلايا مودَعة).`}
            </h2>
            <p className="outcome-dock-desc">
              {f4.emergency_exit
                ? "تم تفعيل الخروج الطارئ بعد انتهاء الأدوار (تحمي شارة الحماية حاملها من خسارة 20 سلامة)."
                : "تم تأمين العبور إلى الطابق الخامس."}
            </p>
          </div>
          {handoffChars.length > 0 && (
            <div className="clearance-grid">
              {handoffChars.map((hc) => (
                <div key={hc.id} className={`clearance-chip ${hc.cleared === false ? "clearance-failed" : "clearance-passed"}`}>
                  <strong>{characterName(hc.id)}</strong>
                  <span>{hc.credits} قرش · {hc.integrity}/100</span>
                  <span className="clearance-via">{clearanceLabel(hc.cleared_via)}</span>
                </div>
              ))}
            </div>
          )}
          {onQuit && (
            <button type="button" className="btn-primary" onClick={onQuit} data-testid="f4-new-game">
              لعبة جديدة
            </button>
          )}
        </footer>
      ) : (
        <footer className="dock-wrapper" aria-label="لوحة السوق والمخزون">
          <div className="mobile-dock-tabs" role="tablist">
            <button type="button" role="tab" aria-selected={mobileTab === "market"} className={mobileTab === "market" ? "active" : ""} onClick={() => setMobileTab("market")}>السوق</button>
            <button type="button" role="tab" aria-selected={mobileTab === "inventory"} className={mobileTab === "inventory" ? "active" : ""} onClick={() => setMobileTab("inventory")}>المخزون</button>
            <button type="button" role="tab" aria-selected={mobileTab === "chars"} className={mobileTab === "chars" ? "active" : ""} onClick={() => setMobileTab("chars")}>الشخصيات</button>
          </div>

          <div className="command-dock floor4-dock" data-mobile-tab={mobileTab}>
            {/* Area A: Market */}
            <div className="dock-card dock-pane-market" data-testid="f4-market">
              <h3 className="dock-card-title">
                <span>السوق</span>
                <span className="dock-card-subtitle">الرصيد المتاح: {remainingCredits} قرش · مودَع {f4.deposited} من {required}</span>
              </h3>
              <div className="market-grid">
                {Object.entries(f4.prices ?? {}).map(([itemId, price]) => {
                  const stock = Math.max(0, (f4.stock?.[itemId] ?? 0) - pendingBuyCount(itemId));
                  const afford = remainingCredits >= price;
                  const inStock = stock >= 1;
                  const reason = !inStock ? "نفد المخزون" : !afford ? "الرصيد غير كافٍ" : "شراء";
                  return (
                    <div key={itemId} className="market-item">
                      <div>
                        <div className="market-item-name">{itemLabel(itemId)}</div>
                        <div className="market-item-meta">{price} قرش · المتوفر: {stock}</div>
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
                <span>المخزون والمفاعل</span>
                <span className="reactor-slots" aria-label={`المفاعل ${f4.deposited} من ${required}`}>
                  {Array.from({ length: required }).map((_, i) => (
                    <span key={i} className={`reactor-slot ${i < f4.deposited ? "filled" : ""}`} />
                  ))}
                </span>
              </h3>
              <div className="inv-summary">
                <span className="inv-pill">خلايا الطاقة: {meCells}</span>
                {(me?.inventory?.repair_kit ?? 0) > 0 && (
                  <span className="inv-pill">مجموعات إصلاح: {me?.inventory?.repair_kit}</span>
                )}
                {docCount > 0 && (
                  <span className="inv-pill">وثائق موثّقة: {docCount}</span>
                )}
                {tokenCount > 0 && (
                  <span className="inv-pill inv-pill-shield">شارة حماية: {tokenCount} (تحمي من −20 سلامة)</span>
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
                    إيداع خلية طاقة
                  </button>
                )}
                {repairKitCount > 0 && (
                  <button
                    type="button"
                    className="btn-secondary btn-sm"
                    disabled={busy}
                    onClick={() => addAction({ action: "use_repair_kit", amount: 1 })}
                  >
                    استخدام مجموعة إصلاح
                  </button>
                )}
                {docCount > 0 && (
                  <button
                    type="button"
                    className="btn-secondary btn-sm"
                    data-testid="f4-open-doc"
                    onClick={() => setDocOpen(true)}
                  >
                    عرض الوثيقة الموثّقة
                  </button>
                )}
              </div>
              <div className="pledge-row">
                <select
                  className="pledge-select"
                  value={effectivePledgeTarget}
                  onChange={(e) => setPledgeTarget(e.target.value)}
                  aria-label="اختر منافساً للتعهد أمامه"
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
                  تعهّد بإيداع
                </button>
              </div>
            </div>

            {/* Area C: Characters & Turn confirmation */}
            <div className="dock-card dock-pane-chars" data-testid="f4-characters">
              <h3 className="dock-card-title">
                <span>الشخصيات والدور</span>
                <span className="dock-card-subtitle">اختر شخصية للمحادثة</span>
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
                      <button type="button" aria-label="إزالة الإجراء" onClick={() => removeAction(i)}>{"×"}</button>
                    </span>
                  ))}
                </div>
              )}
              <div className="dock-confirm-row">
                <span className="dock-card-subtitle">
                  {actions.length === 0 ? "بلا إجراءات (انتظار)" : `${actions.length} إجراء مُختار`}
                </span>
                <button
                  type="button"
                  className="btn-primary btn-sm"
                  data-testid="f4-confirm-turn"
                  disabled={busy}
                  onClick={confirmTurn}
                >
                  تأكيد الدور
                </button>
              </div>
            </div>
          </div>
        </footer>
      )}
    </section>
  );
}
