"""Shared campaign-slice types for floors 3-4 (pure stdlib, no framework imports).

The engine arbitrates; these dataclasses are the internal state. Only the
qualitative impression derived in :func:`impression` may cross to a client
(D11/D17): exact trust/hostility metrics never leave the server.
"""

from __future__ import annotations

from dataclasses import dataclass, field

ROLE_ORDER: tuple[str, ...] = ("victor", "lena", "adrian", "emma")
ALLIED, NEUTRAL, WARY, HOSTILE = "ALLY", "NEUTRAL", "WARY", "HOSTILE"

# Provisional, configurable thresholds (DECISIONS_APPROVED.md SS2.2).
ALLY_TRUST = 65
ALLY_MAX_HOSTILITY = 30
WARY_SUSPICION = 40
WARY_MAX_TRUST = 35
HOSTILE_HOSTILITY = 60


def clamp(v: int, lo: int = 0, hi: int = 100) -> int:
    return max(lo, min(hi, v))


@dataclass
class Relations:
    """Internal directional metrics toward one target (never published raw)."""

    trust: int = 50
    affinity: int = 50
    suspicion: int = 0
    hostility: int = 0

    def apply(self, d_trust: int = 0, d_suspicion: int = 0, d_hostility: int = 0) -> None:
        self.trust = clamp(self.trust + d_trust)
        self.suspicion = clamp(self.suspicion + d_suspicion)
        self.hostility = clamp(self.hostility + d_hostility)


GRID_W, GRID_H = 20, 11

# Per-floor seat tiles (entry positions), indexed by ROLE_ORDER.
FLOOR_SEATS: dict[int, list[tuple[int, int]]] = {
    3: [(5, 4), (14, 4), (5, 8), (14, 8)],  # the four podiums of Le Dilemme
    4: [(3, 3), (16, 3), (3, 8), (16, 8)],  # market stalls corners
}
REACTOR_TILE = (10, 5)


def spawn_tile(role: str, floor: int) -> tuple[int, int]:
    seats = FLOOR_SEATS.get(floor, FLOOR_SEATS[3])
    return seats[ROLE_ORDER.index(role)] if role in ROLE_ORDER else seats[0]


@dataclass
class CharacterState:
    id: str
    integrity: int = 100
    credits: int = 5
    energy_cells: dict[str, int] = field(default_factory=lambda: {r: 0 for r in ROLE_ORDER})
    inventory: dict[str, int] = field(default_factory=dict)
    eliminated: bool = False
    relations: dict[str, Relations] = field(default_factory=dict)
    pos: tuple[int, int] = (0, 0)  # authoritative tile position (server-owned)

    def relation_to(self, target: str) -> Relations:
        if target not in self.relations:
            self.relations[target] = Relations()
        return self.relations[target]

    @property
    def active(self) -> bool:
        return not self.eliminated


def impression(rel: Relations, allied: bool = False) -> str:
    """Only this qualitative label may cross the public projection (SS2.2)."""
    if rel.hostility >= HOSTILE_HOSTILITY:
        return HOSTILE
    if allied or (rel.trust >= ALLY_TRUST and rel.hostility < ALLY_MAX_HOSTILITY):
        return ALLIED
    if rel.suspicion >= WARY_SUSPICION or rel.trust <= WARY_MAX_TRUST:
        return WARY
    return NEUTRAL


@dataclass
class Commitment:
    """Formal promise (D05). kind: COOPERATE_NEXT | SHARE_ITEM | DEPOSIT_PLEDGE (local)."""

    commitment_id: str
    kind: str
    obligor: str
    beneficiary: str
    due_global_turn: int
    subject_id: str | None = None
    amount: int = 0
    status: str = "PENDING"  # PENDING | FULFILLED | VIOLATED | CANCELLED


@dataclass
class AgentMemory:
    """Server-side memory summaries per actor (never published)."""

    fulfilled_by: dict[str, int] = field(default_factory=dict)  # actor -> count kept for me
    betrayed_by: dict[str, int] = field(default_factory=dict)  # actor -> count broken to me
    betrayals_suffered: int = 0
    # Conversation continuity (server-side only, never projected):
    # each entry {"with", "topic", "answer"(accepted/refused/None), "turn"}.
    conversations: list[dict] = field(default_factory=list)
    pending_offers: dict[str, str] = field(
        default_factory=dict
    )  # counterpart -> topic awaiting answer
    answered_offers: dict[str, str] = field(default_factory=dict)  # counterpart -> last answer

    def note_conversation(self, other: str, topic: str, answer, turn: int) -> None:
        self.conversations.append({"with": other, "topic": topic, "answer": answer, "turn": turn})
        self.conversations = self.conversations[-20:]

    def last_conversation_with(self, other: str):
        for c in reversed(self.conversations):
            if c.get("with") == other:
                return c
        return None

    def note_fulfilled(self, actor: str) -> None:
        self.fulfilled_by[actor] = self.fulfilled_by.get(actor, 0) + 1

    def note_betrayed(self, actor: str) -> None:
        self.betrayed_by[actor] = self.betrayed_by.get(actor, 0) + 1
        self.betrayals_suffered += 1


def default_characters() -> dict[str, CharacterState]:
    return {role: CharacterState(id=role, pos=spawn_tile(role, 3)) for role in ROLE_ORDER}


def characters_from_previous_result(data: dict | None) -> dict[str, CharacterState]:
    """Adapter for the official neighbour contract (floor-2 output shape).

    Accepts ``{characters:[{id, integrity, credits, energy_cells, inventory,
    eliminated}], public_events:[...]}``; eliminated characters are excluded
    by callers via ``active``. Unknown/missing input yields a fresh cast.
    """
    chars = default_characters()
    if not data:
        return chars
    for raw in data.get("characters", []):
        cid = raw.get("id")
        if cid in chars:
            c = chars[cid]
            c.integrity = clamp(int(raw.get("integrity", c.integrity)))
            c.credits = max(0, int(raw.get("credits", c.credits)))
            ec = raw.get("energy_cells", 0)
            if isinstance(ec, dict):
                c.energy_cells = {r: int(ec.get(r, 0)) for r in ROLE_ORDER}
            else:
                c.energy_cells = {r: 0 for r in ROLE_ORDER}
            c.inventory = {str(k): int(v) for k, v in dict(raw.get("inventory", {})).items()}
            c.eliminated = bool(raw.get("eliminated", False))
            if raw.get("pos"):
                c.pos = (int(raw["pos"][0]), int(raw["pos"][1]))
            else:
                c.pos = spawn_tile(cid, 3)
            for target, rel in dict(raw.get("relations", {})).items():
                if target in chars:
                    c.relations[target] = Relations(
                        trust=clamp(int(rel.get("trust", 50))),
                        affinity=clamp(int(rel.get("affinity", 50))),
                        suspicion=clamp(int(rel.get("suspicion", 0))),
                        hostility=clamp(int(rel.get("hostility", 0))),
                    )
    return chars


def memories_from_previous_result(data: dict | None) -> dict[str, AgentMemory]:
    """Per-agent private memories carried across floors (server-side only)."""
    out = {r: AgentMemory() for r in ROLE_ORDER}
    if not data:
        return out
    for role, raw in dict(data.get("memories", {})).items():
        if role in out:
            m = out[role]
            m.fulfilled_by = {str(k): int(v) for k, v in dict(raw.get("fulfilled_by", {})).items()}
            m.betrayed_by = {str(k): int(v) for k, v in dict(raw.get("betrayed_by", {})).items()}
            m.betrayals_suffered = int(raw.get("betrayals_suffered", 0))
            convs = raw.get("conversations")
            if isinstance(convs, list):
                m.conversations = [dict(c) for c in convs if isinstance(c, dict)][-20:]
            if isinstance(raw.get("pending_offers"), dict):
                m.pending_offers = {str(k): str(v) for k, v in raw["pending_offers"].items()}
            if isinstance(raw.get("answered_offers"), dict):
                m.answered_offers = {str(k): str(v) for k, v in raw["answered_offers"].items()}
    return out


def apply_commitment_outcome(
    chars: dict[str, CharacterState],
    memories: dict[str, AgentMemory],
    commitment: Commitment,
    fulfilled: bool,
    events: list[dict],
    event_type: str,
) -> None:
    """D06 effects table: kept promise +15 trust; betrayal -35 trust / +25 hostility."""
    obligor = chars[commitment.obligor]
    beneficiary = chars[commitment.beneficiary]
    commitment.status = "FULFILLED" if fulfilled else "VIOLATED"
    if fulfilled:
        beneficiary.relation_to(commitment.obligor).apply(d_trust=15)
        memories[commitment.beneficiary].note_fulfilled(commitment.obligor)
    else:
        beneficiary.relation_to(commitment.obligor).apply(
            d_trust=-35, d_hostility=25, d_suspicion=10
        )
        memories[commitment.beneficiary].note_betrayed(commitment.obligor)
        obligor.relation_to(commitment.beneficiary).apply(d_suspicion=5)
    events.append(
        {
            "type": event_type,
            "commitment_id": commitment.commitment_id,
            "kind": commitment.kind,
            "obligor": commitment.obligor,
            "beneficiary": commitment.beneficiary,
            "audience": sorted({commitment.obligor, commitment.beneficiary}),
        }
    )


def commitment_to_dict(c: Commitment) -> dict:
    return {
        "commitment_id": c.commitment_id,
        "kind": c.kind,
        "obligor": c.obligor,
        "beneficiary": c.beneficiary,
        "due_global_turn": c.due_global_turn,
        "subject_id": c.subject_id,
        "amount": c.amount,
        "status": c.status,
    }


def commitment_from_dict(data: dict) -> Commitment:
    return Commitment(**data)
