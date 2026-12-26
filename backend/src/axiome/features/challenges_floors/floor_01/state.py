"""Données d'une partie de l'étage 1.

Ce fichier ne contient AUCUNE règle du scénario : seulement les données. Les points et
la confiance se modifient avec les outils communs de `common/bonds.py`.
"""

from dataclasses import dataclass, field
from enum import StrEnum
from itertools import combinations
from random import Random

from ..common.bonds import Bonds, PointChange
from ..common.characters import CHARACTERS
from ..common.events import Event
from .config import FloorConfig

__all__ = ["CHARACTERS", "Event"]


class Phase(StrEnum):
    """Moments de l'étage, dans l'ordre où ils se jouent."""

    WRIST = "wrist"  # défi 1
    DOOR = "door"  # défi 2, lumière allumée
    DARK = "dark"  # défi 2, le porteur est seul et la lanterne s'éteint
    LAST_CALL = "last_call"  # dernier appel avant la descente
    REVEAL = "reveal"  # Emma jouée par l'humain : avouer ou taire la lettre N
    FINISHED = "finished"


class Fragment(StrEnum):
    """Nature d'un fragment de clé."""

    TRUE = "true"
    N = "n"  # n'entre pas dans la serrure : sa place est dans le levier du seuil


@dataclass(frozen=True)
class Code:
    """Code reçu par le propriétaire d'un coffre."""

    digits: str
    giver: str
    is_true: bool  # SECRET : ne doit jamais partir vers le navigateur
    is_public: bool  # montré à la lumière (True) ou chuchoté (False)


@dataclass
class FloorState(Bonds):
    """Photographie complète d'une partie. Seul le serveur la possède."""

    config: FloorConfig
    rng: Random  # unique source de hasard : même graine = même partie
    player: str

    phase: Phase = Phase.WRIST
    turn: int = 1
    version: int = 0  # +1 à chaque tour joué, protège contre les doubles envois

    # --- Personnages ---
    points: dict[str, int] = field(default_factory=dict)
    ledger: list[PointChange] = field(default_factory=list)  # chaque gain et chaque perte
    trust: dict[frozenset[str], int] = field(default_factory=dict)
    lies: set[tuple[str, str]] = field(default_factory=set)  # (menteur, victime), prouvé
    showed: set[tuple[str, str]] = field(default_factory=set)  # (montreur, propriétaire)

    # --- Défi 1 ---
    next_of: dict[str, str] = field(default_factory=dict)  # je porte le code de next_of[moi]
    true_codes: dict[str, str] = field(default_factory=dict)  # propriétaire -> 4 chiffres
    received: dict[str, Code] = field(default_factory=dict)  # propriétaire -> code reçu
    spoken: set[str] = field(default_factory=set)  # qui a déjà donné un code
    open_lockers: set[str] = field(default_factory=set)

    # --- Défi 2 ---
    fragments: dict[str, Fragment | None] = field(default_factory=dict)
    n_holder: str = ""
    n_shown: bool = False  # N a été refusé devant tout le monde
    known_fragments: set[str] = field(default_factory=set)  # qui a examiné le sien
    lever_known: set[str] = field(default_factory=set)  # qui a examiné le levier du seuil
    inserted: int = 0
    door_ready_turn: int | None = None  # premier tour où la porte peut s'ouvrir
    outside: list[str] = field(default_factory=list)  # encore dans le dortoir
    holder: str | None = None
    door_open: bool = False  # vrai tant que le levier de la salle est réellement tenu
    holder_rewarded: bool = False
    already_dark: bool = False  # la lanterne ne s'éteint qu'une fois par partie
    idle_turns: int = 0  # tours où la porte était prête sans volontaire
    idle_before_hold: int = 0  # valeur de idle_turns quand le levier a été pris
    promises: dict[str, bool] = field(default_factory=dict)  # a dit « Je reviens » ?
    returners: set[str] = field(default_factory=set)  # tient le levier du seuil
    came_back: set[str] = field(default_factory=set)  # est revenu au moins une fois
    refused: set[str] = field(default_factory=set)  # est revenu, mais le porteur n'a pas lâché
    promises_kept: list[str] = field(default_factory=list)  # jugé à la fin par door.settle
    promises_broken: list[str] = field(default_factory=list)
    left_behind: set[tuple[str, str]] = field(default_factory=set)  # (parti, abandonné)

    # --- Fin ---
    success: bool | None = None
    eliminated: str | None = None
    decisions: list[str] = field(default_factory=list)  # résumé des choix du joueur

    # --- Dialogue ---
    lines_used: dict[tuple[str, str], int] = field(default_factory=dict)  # variantes déjà dites

    # ------------------------------------------------------------------ outils

    @property
    def inside(self) -> list[str]:
        """Personnages déjà passés de l'autre côté de la porte."""
        return [c for c in CHARACTERS if c not in self.outside]

    @property
    def door_usable(self) -> bool:
        """Vrai si les trois fragments étaient en place avant le début de ce tour."""
        return self.door_ready_turn is not None and self.turn >= self.door_ready_turn

    def giver_of(self, owner: str) -> str:
        """Retourne la personne dont le bracelet porte le code de `owner`."""
        return next(c for c, target in self.next_of.items() if target == owner)


def new_state(player: str, seed: int, config: FloorConfig) -> FloorState:
    """Prépare une partie : anneau des bracelets, codes des coffres et fragments.

    Tout est tiré avec `seed`, donc une partie peut être rejouée à l'identique.
    """
    if player not in CHARACTERS:
        raise ValueError(f"Personnage inconnu : {player}")

    rng = Random(seed)
    state = FloorState(config=config, rng=rng, player=player)
    state.points = dict.fromkeys(CHARACTERS, config.starting_points)
    state.trust = {frozenset(pair): 0 for pair in combinations(CHARACTERS, 2)}
    state.outside = list(CHARACTERS)

    # Un seul anneau : celui que j'aide n'est jamais celui qui peut m'aider.
    order = list(CHARACTERS)
    rng.shuffle(order)
    state.next_of = {who: order[(i + 1) % len(order)] for i, who in enumerate(order)}

    # Quatre codes différents, tirés sans remise.
    numbers = rng.sample(range(1000, 10000), len(CHARACTERS))
    state.true_codes = {who: str(number) for who, number in zip(CHARACTERS, numbers, strict=True)}

    # Trois vrais fragments et N, distribués au hasard.
    fragments = [Fragment.TRUE, Fragment.TRUE, Fragment.TRUE, Fragment.N]
    rng.shuffle(fragments)
    state.fragments = dict(zip(CHARACTERS, fragments, strict=True))
    state.n_holder = next(c for c, f in state.fragments.items() if f is Fragment.N)
    return state
