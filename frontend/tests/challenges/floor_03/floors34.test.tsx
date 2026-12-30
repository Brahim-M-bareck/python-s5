import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { FloorThree as Floor3Panel } from "../../../src/features/challenges_floors/floor_03/FloorThree";
import { FloorFour as Floor4Panel } from "../../../src/features/challenges_floors/floor_04/FloorFour";
import {
  characterName,
  choiceLabel,
  impressionLabel,
  itemLabel,
  portraitPath,
} from "../../../src/features/challenges_floors/social/labels";
import { panelText, type PublicState } from "../../../src/features/challenges_floors/social/types";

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
const FRENCH_REGRESSIONS = /(Coopérer|Garder la récompense|S'abstenir|Confirmer le tour|prochain tour|Étage 4|Déposé|Scène de l'étage|emprunt|intérêt)/i;

describe("floor 3 panel (Arabic RTL structured UI)", () => {
  it.each(["victor", "lena", "adrian", "emma"])("uses %s and only living opponents as pledge targets", (player) => {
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
    const html = renderToStaticMarkup(<Floor3Panel state={fixture(false)} onSubmit={() => undefined} talk={noTalk} />);
    expect(html).toContain('dir="rtl"');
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
    expect(html).not.toContain("تأكيد الدوار");
    expect(html).not.toContain("اللغاز");
    expect(html).not.toMatch(FRENCH_REGRESSIONS);
    expect(visibleText(html)).not.toMatch(/\d+\s*%/);
  });

  it("reveals Arabic outcome and transition button when floor 3 is finished", () => {
    const html = renderToStaticMarkup(
      <Floor3Panel state={fixture(true)} onSubmit={() => undefined} talk={noTalk} onContinue={() => undefined} />,
    );
    expect(html).toContain("فُتحت البوابة");
    expect(html).toContain("الانتقال إلى الطابق الرابع");
    expect(html).not.toMatch(FRENCH_REGRESSIONS);
  });

  it("offers a new game when the player is eliminated on floor 3", () => {
    const state = fixture(true);
    state.floor3 = { ...state.floor3, success: false, eliminated_id: "victor" };
    const html = renderToStaticMarkup(
      <Floor3Panel state={state} onSubmit={() => undefined} talk={noTalk} onQuit={() => undefined} />,
    );
    expect(html).toContain("انتهت اللعبة");
    expect(html).toContain('data-testid="f3-new-game"');
    const won = renderToStaticMarkup(
      <Floor3Panel state={fixture(true)} onSubmit={() => undefined} talk={noTalk} onQuit={() => undefined} />,
    );
    expect(won).not.toContain('data-testid="f3-new-game"');
  });

  it("uses qualitative Arabic impressions and valid portrait asset slugs", () => {
    expect(impressionLabel("WARY")).toBe("متيقّظ");
    expect(choiceLabel("keep_reward")).toBe("الاحتفاظ بالمكافأة");
    expect(characterName("victor")).toBe("فيكتور");
    expect(portraitPath("lena", "neutre")).toBe("/design/characters/lena-neutre.png");
    const html = renderToStaticMarkup(<Floor3Panel state={fixture(false)} onSubmit={() => undefined} talk={noTalk} />);
    expect(html).not.toMatch(/\btrust\b/i);
    expect(visibleText(html)).not.toMatch(/\d+\s*%/);
  });
});

describe("floor 4 panel (Arabic RTL structured UI)", () => {
  it("shows Arabic market cards, inventory, reactor progress, and no French/English leaks", () => {
    expect(itemLabel("energy_cell")).toBe("خلية طاقة");
    const st = fixture(true);
    st.group[0].inventory = { repair_kit: 1, confidential_document: 1, protection_token: 1 };
    st.floor4.verified_document = { public_facts: ["FLOOR2_DOOR_OPENED"], floor4_deposited: 0, floor4_required: 3 };
    st.ai_status = { mode: "groq", model: "openai/gpt-oss-20b", llm_proposals: 3, fallback_proposals: 0 };
    const html = renderToStaticMarkup(<Floor4Panel state={st} onSubmit={() => undefined} talk={noTalk} />);
    expect(html).toContain('dir="rtl"');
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
    expect(html).not.toContain("3 CR");
    expect(html).not.toMatch(FRENCH_REGRESSIONS);
  });
});

describe("server sentences on the social floors (R-06)", () => {
  it("shows the Arabic version of a three-language sentence, and keeps a plain string", () => {
    const clue = { fr: "La troisième position est (★).", en: "The third position is (★).", ar: "الموضع الثالث هو (★)." };
    expect(panelText(clue)).toBe("الموضع الثالث هو (★).");
    expect(panelText("victor")).toBe("victor");
  });
});
