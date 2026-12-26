import { useCallback, useEffect, useState } from "react";
import { createGame, getGame, playFloor3, playFloor4, type PublicState } from "./api";
import { Floor3Panel } from "./Floor3Panel";
import { Floor4Panel } from "./Floor4Panel";
import "./styles.css";

const SCENARIOS: Array<[string, string]> = [
  ["s01-rich", "1 — فيكتور ثري"],
  ["s02-poor", "2 — فيكتور قليل الموارد"],
  ["s03-alliance", "3 — تحالف لينا وإيما"],
  ["s04-betrayal", "4 — خيانة أدريان"],
  ["s05-secret-info", "5 — معلومة سرية لدى إيما"],
  ["s06-conflict", "6 — تعارض الأهداف"],
  ["s07-broken-promise", "7 — وعد منكوث بحق فيكتور"],
  ["s08-unbalanced", "8 — موارد غير متوازنة"],
  ["s09-favorable", "9 — سجلّ إيجابي"],
  ["s10-unfavorable", "10 — سجلّ سلبي"],
];

export default function App() {
  const [state, setState] = useState<PublicState | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [turnError, setTurnError] = useState<string | null>(null);
  const [advanceToFloor4, setAdvanceToFloor4] = useState(false);
  const [scenario, setScenario] = useState(SCENARIOS[0][0]);

  const load = useCallback(async (slug: string | null) => {
    try {
      let previous: Record<string, unknown> | null = null;
      if (slug) {
        const r = await fetch(`/design/fixtures/${slug}.json`);
        if (!r.ok) throw new Error(`تعذّر العثور على بيانات السيناريو (${r.status})`);
        previous = (await r.json()) as Record<string, unknown>;
      }
      const created = await createGame("victor", previous);
      try { localStorage.setItem("axiome-session", created.session_id); } catch { /* private mode */ }
      setAdvanceToFloor4(false);
      setTurnError(null);
      setState(created);
      setError(null);
    } catch (e) {
      setError(`تعذّر الوصول إلى خادم اللعبة: ${String(e)}`);
    }
  }, []);

  const start = useCallback((slug: string | null) => {
    try { localStorage.removeItem("axiome-session"); } catch { /* ignore */ }
    setBusy(true);
    void load(slug).finally(() => setBusy(false));
  }, [load]);

  // Resume the persisted session from ?session=<id> or localStorage after refresh.
  useEffect(() => {
    let cancelled = false;
    try {
      const fromUrl = new URLSearchParams(window.location.search).get("session");
      const sid = fromUrl || localStorage.getItem("axiome-session");
      if (!sid) return;
      if (fromUrl) localStorage.setItem("axiome-session", fromUrl);
      void getGame(sid).then((st) => {
        if (cancelled) return;
        setState(st);
        if (st.floor3.finished) setAdvanceToFloor4(true);
      }).catch(() => { try { localStorage.removeItem("axiome-session"); } catch { /* ignore */ } });
    } catch { /* storage unavailable */ }
    return () => { cancelled = true; };
  }, []);

  // WebSocket: server pushes the authoritative projection after each turn.
  useEffect(() => {
    if (!state) return;
    const url = `ws://127.0.0.1:8000/games/${state.session_id}/ws`;
    let socket: WebSocket | null = null;
    try {
      socket = new WebSocket(url);
      socket.onmessage = (ev) => {
        try {
          const msg = JSON.parse(String(ev.data)) as { type?: string; state?: PublicState };
          if (msg.type === "state.updated" && msg.state) setState(msg.state);
        } catch { /* keepalive noise */ }
      };
    } catch { /* HTTP responses remain authoritative */ }
    return () => socket?.close();
  }, [state?.session_id]); // eslint-disable-line react-hooks/exhaustive-deps

  if (error) return (
    <main className="boot" dir="rtl" lang="ar">
      <div className="boot-card">
        <h1>برج الاختبارات العشرة — AXIOME</h1>
        <p className="boot-error" role="alert">{error}</p>
        <p className="boot-note">شغّل الخادم الخلفي ثم أعد المحاولة. لا تُعرض بيانات وهمية.</p>
        <button type="button" className="btn-primary" onClick={() => start(null)}>إعادة المحاولة</button>
      </div>
    </main>
  );

  if (!state) return (
    <main className="boot" dir="rtl" lang="ar">
      <div className="boot-card">
        <h1>برج الاختبارات العشرة — AXIOME</h1>
        <p className="boot-intro">
          أنت <strong>فيكتور</strong>، المخطّط. الشخصيات الثلاث الأخرى (<strong>لينا</strong>، <strong>أدريان</strong>، <strong>إيما</strong>) تقرّر بشكل مستقل وفق أهدافها وذاكرتها.
        </p>
        <label className="boot-field">
          <span>سيناريو الانتقال من الطابق الثاني إلى الثالث (بيانات اختبار):</span>
          <select value={scenario} onChange={(e) => setScenario(e.target.value)}>
            {SCENARIOS.map(([slug, label]) => <option key={slug} value={slug}>{label}</option>)}
          </select>
        </label>
        <div className="boot-actions">
          <button type="button" className="btn-primary" disabled={busy} onClick={() => start(null)}>
            لعبة جديدة — دخول مباشر إلى الطابق الثالث
          </button>
          <button type="button" className="btn-secondary" disabled={busy} onClick={() => start(scenario)}>
            المتابعة بعد الطابق الثاني (السيناريو المختار)
          </button>
        </div>
        <p className="boot-note">
          هذه البيانات مطابقة لعقد مخرجات الطابق الثاني (الطابق الثاني غير منفَّذ بعد في هذا الفرع).
        </p>
        {busy && <p className="boot-status">جارٍ الاتصال بالبرج…</p>}
      </div>
    </main>
  );

  const submit3 = async (choice: string, pledges: Array<Record<string, string>>, destination?: [number, number] | null, puzzle?: string[] | null) => {
    setBusy(true);
    try {
      setTurnError(null);
      setState((await playFloor3(state.session_id, choice, pledges, destination, puzzle)).projection);
    } catch (e) {
      console.error(e);
      setTurnError("تعذّر تنفيذ هذا الدور. تحقّق من اختياراتك ثم حاول مرة أخرى.");
    } finally {
      setBusy(false);
    }
  };

  const submit4 = async (actions: Array<Record<string, unknown>>, destination?: [number, number] | null) => {
    setBusy(true);
    try {
      setTurnError(null);
      setState((await playFloor4(state.session_id, actions, destination)).projection);
    } catch (e) {
      console.error(e);
      setTurnError("تعذّر تنفيذ هذا الدور. تحقّق من الإجراءات المختارة ثم حاول مرة أخرى.");
    } finally {
      setBusy(false);
    }
  };

  return (
    <main className="app game-app" dir="rtl" lang="ar">
      {!state.floor3.finished || !advanceToFloor4 ? (
        <Floor3Panel
          state={state}
          busy={busy}
          errorMessage={turnError}
          onClearError={() => setTurnError(null)}
          onStateUpdate={setState}
          onSubmit={(c, p, d, pz) => void submit3(c, p, d, pz)}
          onContinue={() => setAdvanceToFloor4(true)}
        />
      ) : (
        <Floor4Panel
          state={state}
          busy={busy}
          errorMessage={turnError}
          onClearError={() => setTurnError(null)}
          onStateUpdate={setState}
          onSubmit={(a, d) => void submit4(a, d)}
        />
      )}
    </main>
  );
}
