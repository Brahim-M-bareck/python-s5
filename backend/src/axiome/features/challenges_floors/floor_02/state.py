"""Données de l'étage 2. Aucune règle ici.

L'étage commence avec ce que l'étage 1 a laissé : points, confiance, mensonges prouvés et
abandons. C'est le rôle de `CarryOver`.
"""

from dataclasses import dataclass, field
from enum import StrEnum
from random import Random

from ..common.bonds import Bonds, PointChange
from ..common.characters import CHARACTERS
from ..common.events import Event
from ..floor_01.state import FloorState
from .config import FloorTwoConfig
from .documents import Document, deal_documents

__all__ = ["CHARACTERS", "Event"]


class Phase(StrEnum):
    """Moments de l'étage."""

    FILE = "file"  # défi 1
    DESK = "desk"  # défi 2
    VOTE = "vote"  # seulement en cas d'échec, à trois ou quatre
    FINISHED = "finished"


class Fate(StrEnum):
    """Ce qu'est devenu un dossier. L'étage 7 s'en souviendra."""

    RETURNED = "returned"
    SHREDDED = "shredded"
    KEPT = "kept"


@dataclass(frozen=True)
class CarryOver:
    """Ce qui passe d'un étage au suivant."""

    survivors: tuple[str, ...]
    points: dict[str, int]
    trust: dict[frozenset[str], int]
    lies: frozenset[tuple[str, str]]  # (menteur, victime)
    left_behind: frozenset[tuple[str, str]]  # (parti, abandonné)

    @classmethod
    def from_floor_one(cls, state: FloorState) -> "CarryOver":
        """Copie l'héritage de l'étage 1 sans garder de lien avec son état."""
        survivors = tuple(c for c in CHARACTERS if c != state.eliminated)
        return cls(
            survivors=survivors,
            points={c: state.points[c] for c in survivors},
            trust={pair: v for pair, v in state.trust.items() if pair <= set(survivors)},
            lies=frozenset(state.lies),
            left_behind=frozenset(state.left_behind),
        )


@dataclass
class Proposal:
    """Un document posé devant l'archiviste, en attente de signature."""

    document: Document
    depositor: str
    turn: int


@dataclass
class FloorTwoState(Bonds):
    """Photographie complète de la partie. Seul le serveur la possède."""

    config: FloorTwoConfig
    rng: Random
    seed: int  # choisit les variantes des répliques sans toucher à `rng`
    player: str
    survivors: list[str]
    points: dict[str, int]
    trust: dict[frozenset[str], int]
    lies: frozenset[tuple[str, str]]
    left_behind: frozenset[tuple[str, str]]
    points_before: dict[str, int]  # points en arrivant à cet étage

    ledger: list[PointChange] = field(default_factory=list)  # chaque gain et chaque perte
    phase: Phase = Phase.FILE
    turn: int = 1
    version: int = 0

    # --- Défi 1 ---
    subject_of: dict[str, str] = field(default_factory=dict)  # je tiens le dossier de…
    file_document: dict[str, Document] = field(default_factory=dict)  # ce que LIRE révèle
    opened: set[str] = field(default_factory=set)  # qui a brisé le sceau
    fates: dict[str, Fate] = field(default_factory=dict)  # détenteur -> décision
    word_given: set[tuple[str, str]] = field(default_factory=set)  # (a, b) : a épargnera b

    # --- Défi 2 ---
    documents: list[Document] = field(default_factory=list)
    reading_order: dict[str, list[Document]] = field(default_factory=dict)
    known: dict[str, set[str]] = field(default_factory=dict)  # personnage -> documents lus
    verified: dict[str, set[str]] = field(default_factory=dict)  # appris par un dossier
    claims: dict[str, dict[str, bool]] = field(default_factory=dict)  # doc -> qui -> vrai ?
    proposals: dict[str, Proposal] = field(default_factory=dict)
    ever_proposed: set[str] = field(default_factory=set)  # même retirés depuis
    archived: list[Document] = field(default_factory=list)
    withdrew: set[str] = field(default_factory=set)
    adrian_accused: bool = False  # la copie du registre a été proposée
    confessed: set[str] = field(default_factory=set)  # l'étage 7 s'en souviendra
    forger_pair: tuple[str, ...] = ()  # qui a déposé et signé le faux archivé
    victor_sets_trap: bool = False  # humeur de Victor pour cette partie
    adrian_rushes_on: int | None = None  # tour où Adrian s'emballe, ou None

    # --- Fin ---
    success: bool | None = None
    eliminated: str | None = None
    votes_received: dict[str, int] = field(default_factory=dict)
    word_broken: set[str] = field(default_factory=set)
    # La vérité que personne n'a choisie. Rien ne la lit à cet étage : l'étage 7 en a
    # besoin, car c'est là que la boîte sera ouverte. Ne pas la supprimer.
    shadow: Document | None = None
    decisions: list[str] = field(default_factory=list)  # résumé des choix du joueur

    # --- Dialogue ---
    said: set[tuple[str, str]] = field(default_factory=set)  # (personnage, phrase) déjà dite
    beats: set[str] = field(default_factory=set)  # moments qui n'ont lieu qu'une fois
    silent_turns: int = 0  # tours d'attente du joueur au bureau, à la suite
    tell_remarks: int = 0  # fois où l'on a relevé un geste du joueur

    # ------------------------------------------------------------------ outils

    @property
    def others(self) -> list[str]:
        """Les survivants contrôlés par l'ordinateur."""
        return [who for who in self.survivors if who != self.player]

    @property
    def missing(self) -> str | None:
        """La personne tombée à l'étage 1, ou None. À deux, la première des absentes."""
        return next((who for who in CHARACTERS if who not in self.survivors), None)

    @property
    def last_turn(self) -> int:
        """Dernier tour du bureau, selon le nombre de survivants."""
        return self.config.desk_turns(len(self.survivors))

    @property
    def is_pair(self) -> bool:
        """À deux, il n'y a ni signature ni vote."""
        return len(self.survivors) == 2

    @property
    def free_places(self) -> int:
        """Places encore libres : un document en attente occupe déjà la sienne."""
        return self.config.places - len(self.archived) - len(self.proposals)

    @property
    def desk_closed(self) -> bool:
        """Un faux archivé ou trois vérités : l'archiviste ne prend plus rien."""
        return bool(self.forger_pair) or len(self.archived) >= self.config.places

    @property
    def timed_out(self) -> bool:
        """Vrai si l'étage a échoué faute de temps, et non à cause d'un faux."""
        return self.success is False and not self.forger_pair

    @property
    def forgery(self) -> Document | None:
        """Le faux archivé, s'il y en a un."""
        return next((d for d in self.archived if not d.is_true), None)

    def first_votes(self) -> dict[str, int]:
        """Voix que chacun porte avant le vote : seuls les responsables du faux en ont."""
        extra = self.config.forger_votes
        return {who: extra if who in self.forger_pair else 0 for who in self.survivors}

    def document(self, document_id: str) -> Document:
        """Retrouve un document par son identifiant."""
        return next(d for d in self.documents if d.id == document_id)

    def on_desk(self, document: Document) -> bool:
        """Vrai si le document n'est ni proposé ni archivé."""
        return document.id not in self.proposals and document not in self.archived

    def knows(self, who: str, document: Document) -> bool:
        """Vrai s'il a examiné ce document, ou appris sa valeur dans un dossier."""
        return document.id in self.known[who] or document.id in self.verified[who]


def new_state(player: str, seed: int, carry: CarryOver, config: FloorTwoConfig) -> FloorTwoState:
    """Prépare l'étage : dossiers en anneau et six documents mélangés."""
    if player not in carry.survivors:
        raise ValueError(f"{player} n'a pas survécu à l'étage précédent")
    rng = Random(f"floor-2:{seed}")  # hasard indépendant de celui de l'étage 1
    survivors = list(carry.survivors)
    state = FloorTwoState(
        config=config,
        rng=rng,
        seed=seed,
        player=player,
        survivors=survivors,
        points=dict(carry.points),
        trust=dict(carry.trust),
        lies=carry.lies,
        left_behind=carry.left_behind,
        points_before=dict(carry.points),
        documents=deal_documents(rng),
    )
    ring = survivors[:]
    rng.shuffle(ring)
    state.subject_of = {who: ring[(i + 1) % len(ring)] for i, who in enumerate(ring)}
    for who in survivors:
        state.file_document[who] = rng.choice(state.documents)
        state.reading_order[who] = rng.sample(state.documents, len(state.documents))
        state.known[who] = set()
        state.verified[who] = set()
    _draw_moods(state, seed)
    return state


def _draw_moods(state: FloorTwoState, seed: int) -> None:
    """Décide si Victor tend un piège et si Adrian s'emballe pendant cette partie.

    Ce tirage a son propre hasard : modifier une chance ne change pas les documents.
    """
    config, mood = state.config, Random(f"floor-2-moods:{seed}")
    state.victor_sets_trap = mood.randrange(100) < config.victor_trap_chance
    rush_turn = mood.randint(*config.adrian_rush_turns)
    if mood.randrange(100) < config.adrian_rush_chance:
        state.adrian_rushes_on = rush_turn
