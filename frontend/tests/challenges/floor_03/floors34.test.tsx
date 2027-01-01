import { readFileSync } from "node:fs";
import { join } from "node:path";
import { renderToStaticMarkup } from "react-dom/server";
import { afterAll, beforeAll, describe, expect, it, vi } from "vitest";
import { FloorThree as Floor3Panel } from "../../../src/features/challenges_floors/floor_03/FloorThree";
import { FloorFour as Floor4Panel } from "../../../src/features/challenges_floors/floor_04/FloorFour";
import {
  characterName,
  choiceLabel,
  impressionLabel,
  itemLabel,
  portraitPath,
} from "../../../src/features/challenges_floors/social/labels";
import { knows, say, setLanguage, type Language } from "../../../src/features/challenges_floors/shared/language";
import type { PublicState } from "../../../src/features/challenges_floors/social/types";

const member = (id: string, isPlayer = false) => ({
  id,
  is_player: isPlayer,
  eliminated: false,
  credits: 5,
  integrity: 100,
  energy_cells: { victor: 0, lena: 0, adrian: 0, emma: 0 },
  inventory: {},
  pos: [5, 4] as [number, number],
  impressions: { victor: "NEUTRAL", lena: "ALLY", adrian: "WARY", emma: "NEUTRAL" },
});

function fixture(finished = false): PublicState {
  return {
    session_id: "s1",
    player_role: "victor",
    global_turn: 0,
    floor3: {
      floor: 3,
      turn: 0,
      max_turns: 5,
      choices_revealed: finished,
      votes: finished ? { victor: "cooperate", emma: "cooperate", lena: "keep_reward", adrian: "keep_reward" } : {},
      finished,
      success: finished ? true : null,
      eliminated_id: null,
      puzzle_hints: { clues_received: false, positions_known: 0 },
    },
    floor4: {
      turn: 0,
      max_turns: 8,
      deposited: 0,
      required: 3,
      stock: { energy_cell: 5, repair_kit: 4 },
      prices: { energy_cell: 3, repair_kit: 4 },
      finished: false,
      success: null,
      emergency_exit: false,
    },
    group: [member("victor", true), member("lena"), member("adrian"), member("emma")],
    events: [],
    floor5_handoff: null,
  };
}

const visibleText = (html: string) => html.replace(/<[^>]+>/g, " ");

const noTalk = () => Promise.reject(new Error("not used in static rendering"));
const ARABIC = /[\u0600-\u06ff]/;
/** Visible text without the language switch, which names every language in its own script. */
const screenText = (html: string) => visibleText(html.replace(/<div class="languages"[\s\S]*?<\/div>/, ""));
const FRENCH_REGRESSIONS = /(Coopérer|Garder la récompense|S’abstenir|Confirmer le tour|prochain tour|Étage 0|Déposer|énigme|Réacteur)/i;

// The tests run in Node: give `setLanguage` the little of the page it touches.
beforeAll(() => {
  vi.stubGlobal("document", { documentElement: {}, fonts: { add: () => undefined } });
  vi.stubGlobal("FontFace", class { load() { return Promise.resolve(this); } });
});
afterAll(() => {
  setLanguage("fr");
  vi.unstubAllGlobals();
});
const inLanguage = (language: Language) => setLanguage(language);

describe("floor 3 panel", () => {
  it.each(["victor", "lena", "adrian", "emma"])("uses %s and only living opponents as pledge targets", (player) => {
    inLanguage("ar");
    const state = fixture(false);
    state.player_role = player;
    const dead = state.group.find((g) => g.id !== player)!.id;
    state.group = state.group.map((g) => ({ ...g, is_player: g.id === player, eliminated: g.id === dead }));
    for (const Panel of [Floor3Panel, Floor4Panel]) {
      const html = renderToStaticMarkup(<Panel state={state} onSubmit={() => undefined} talk={noTalk} />);
      expect(html).toContain(`أنت · ${characterName(player)}`);
      expect(html).not.toContain(`<option value="${player}"`);
      expect(html).not.toContain(`<option value="${dead}"`);
      expect(html).toMatch(/<option value="[a-z]+" selected=""/);
    }
  });

  it("renders Arabic choices, character dock, and puzzle launcher with no stacked overlays", () => {
    inLanguage("ar");
    const html = renderToStaticMarkup(<Floor3Panel state={fixture(false)} onSubmit={() => undefined} talk={noTalk} />);
    expect(html).toContain("الطابق 03");
    expect(html).toContain("التعاون");
    expect(html).toContain("الاحتفاظ بالمكافأة");
    expect(html).toContain("الامتناع");
    expect(html).toContain("تأكيد الدور");
    expect(html).toContain("فتح اللغز");
    expect(html).toContain("لينا");
    expect(html).toContain("أدريان");
    expect(html).toContain("إيما");
    expect(html).not.toContain("inworld-choices");
    expect(visibleText(html)).not.toMatch(FRENCH_REGRESSIONS);
    expect(visibleText(html)).not.toMatch(/\d+\s*%/);
  });

  it.each([
    ["fr", "Étage 03", "Coopérer", "Confirmer le tour", "Ouvrir l’énigme"],
    ["en", "Floor 03", "Cooperate", "Confirm the turn", "Open the puzzle"],
  ] as const)("renders the floor 3 screen in %s with no Arabic left", (language, floor, cooperate, confirm, puzzle) => {
    inLanguage(language);
    const html = renderToStaticMarkup(<Floor3Panel state={fixture(false)} onSubmit={() => undefined} talk={noTalk} />);
    for (const text of [floor, cooperate, confirm, puzzle]) expect(html).toContain(text);
    expect(screenText(html)).not.toMatch(ARABIC);
  });

  it("reveals the outcome and transition button when floor 3 is finished", () => {
    inLanguage("ar");
    const html = renderToStaticMarkup(
      <Floor3Panel state={fixture(true)} onSubmit={() => undefined} talk={noTalk} onContinue={() => undefined} />,
    );
    expect(html).toContain("فُتحت البوابة");
    expect(html).toContain("الانتقال إلى الطابق الرابع");
    inLanguage("en");
    const english = renderToStaticMarkup(
      <Floor3Panel state={fixture(true)} onSubmit={() => undefined} talk={noTalk} onContinue={() => undefined} />,
    );
    expect(english).toContain("Go to floor 4");
  });

  it("offers a new game when the player is eliminated on floor 3", () => {
    inLanguage("ar");
    const state = fixture(true);
    state.floor3 = { ...state.floor3, success: false, eliminated_id: "victor" };
    const html = renderToStaticMarkup(
      <Floor3Panel state={state} onSubmit={() => undefined} talk={noTalk} onQuit={() => undefined} />,
    );
    expect(html).toContain("انتهت اللعبة");
    expect(html).toContain('data-testid="f3-new-game"');
    inLanguage("fr");
    const french = renderToStaticMarkup(
      <Floor3Panel state={state} onSubmit={() => undefined} talk={noTalk} onQuit={() => undefined} />,
    );
    expect(french).toContain("vous êtes éliminé\u00a0: la partie est terminée");
    const won = renderToStaticMarkup(
      <Floor3Panel state={fixture(true)} onSubmit={() => undefined} talk={noTalk} onQuit={() => undefined} />,
    );
    expect(won).not.toContain('data-testid="f3-new-game"');
  });

  it("uses qualitative impressions and valid portrait asset slugs", () => {
    inLanguage("ar");
    expect(impressionLabel("WARY")).toBe("متيقّظ");
    expect(choiceLabel("keep_reward")).toBe("الاحتفاظ بالمكافأة");
    expect(characterName("victor")).toBe("فيكتور");
    inLanguage("en");
    expect(impressionLabel("WARY")).toBe("Wary");
    expect(characterName("victor")).toBe("Victor");
    expect(portraitPath("lena", "neutre")).toBe("/design/characters/lena-neutre.png");
    const html = renderToStaticMarkup(<Floor3Panel state={fixture(false)} onSubmit={() => undefined} talk={noTalk} />);
    expect(html).not.toMatch(/\btrust\b/i);
    expect(visibleText(html)).not.toMatch(/\d+\s*%/);
  });
});

describe("floor 4 panel", () => {
  const floor4State = () => {
    const st = fixture(true);
    st.group[0].inventory = { repair_kit: 1, confidential_document: 1, protection_token: 1 };
    st.floor4.verified_document = { public_facts: ["FLOOR2_DOOR_OPENED"], floor4_deposited: 0, floor4_required: 3 };
    st.ai_status = { mode: "groq", model: "openai/gpt-oss-20b", llm_proposals: 3, fallback_proposals: 0 };
    return st;
  };

  it("shows Arabic market cards, inventory, reactor progress, and no French/English leaks", () => {
    inLanguage("ar");
    expect(itemLabel("energy_cell")).toBe("خلية طاقة");
    const html = renderToStaticMarkup(<Floor4Panel state={floor4State()} onSubmit={() => undefined} talk={noTalk} />);
    expect(html).toContain("الطابق 04");
    expect(html).toContain("الذكاء: مباشر");
    expect(html).toContain("خلية طاقة");
    expect(html).toContain("3 قرش");
    expect(html).toContain("المخزون والمفاعل");
    expect(html).toContain("مودَع 0 من 3");
    expect(html).toContain("استخدام مجموعة إصلاح");
    expect(html).toContain("عرض الوثيقة الموثّقة");
    expect(html).toContain("شارة حماية");
    expect(html).toContain("تعهّد بإيداع");
    expect(html).toContain("تأكيد الدور");
    expect(html).not.toContain("inworld-choices");
    expect(html).not.toContain("energy_cell");
    expect(visibleText(html)).not.toMatch(FRENCH_REGRESSIONS);
  });

  it.each([
    ["fr", ["Étage 04", "Cellule d’énergie", "3 CR", "Inventaire et réacteur", "Promettre un dépôt"]],
    ["en", ["Floor 04", "Energy cell", "3 CR", "Inventory and reactor", "Promise a deposit"]],
  ] as const)("renders the floor 4 screen in %s with no Arabic left", (language, expected) => {
    inLanguage(language);
    const html = renderToStaticMarkup(<Floor4Panel state={floor4State()} onSubmit={() => undefined} talk={noTalk} />);
    for (const text of expected) expect(html).toContain(text);
    expect(screenText(html)).not.toMatch(ARABIC);
  });
});

describe("server sentences on the social floors (R-06)", () => {
  it("are shown in the chosen language, and a plain string stays as is", () => {
    const clue = { fr: "La troisième position est (★).", en: "The third position is (★).", ar: "الموضع الثالث هو (★)." };
    inLanguage("ar");
    expect(say(clue)).toBe("الموضع الثالث هو (★).");
    inLanguage("en");
    expect(say(clue)).toBe("The third position is (★).");
    expect(say("victor")).toBe("victor");
  });
});

describe("floors 3-4 catalogue (R-07b)", () => {
  const SOURCES = join(import.meta.dirname, "../../../src/features/challenges_floors");
  const FILES = [
    "floor_03/FloorThree.tsx", "floor_04/FloorFour.tsx", "social/Hud.tsx", "social/DialogueOverlay.tsx",
    "social/MapScene.tsx", "social/labels.ts",
  ];

  it("knows every French sentence the screens write", () => {
    const missing = FILES.flatMap((file) => {
      const text = readFileSync(join(SOURCES, file), "utf8");
      const calls = [...text.matchAll(/\b(?:say|tr)\(\s*"([^"]+)"/g)].map((m) => m[1]);
      const plain = [...text.matchAll(/(?:text:|SHARE_HINT =|emma:|adrian:|lena:) "([^"]+)"/g)].map((m) => m[1]);
      const labels = file.endsWith("labels.ts") ? [...text.matchAll(/:\s*"([^"/]+)",/g)].map((m) => m[1]) : [];
      return [...calls, ...plain, ...labels].filter((french) => !knows(french)).map((french) => `${file}: ${french}`);
    });
    expect(missing).toEqual([]);
  });

  it("writes no Arabic directly in the screens", () => {
    for (const file of FILES) expect(readFileSync(join(SOURCES, file), "utf8"), file).not.toMatch(ARABIC);
  });
});
