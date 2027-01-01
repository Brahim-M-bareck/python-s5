"""Création, sauvegarde et reprise des parties.

Une partie est déterministe : la graine et la liste des actions suffisent pour la
reconstruire exactement. La sauvegarde est donc minuscule et ne contient aucun état
calculé qui pourrait devenir incohérent.

Toutes les vues sont construites sous le même verrou que les tours : le navigateur ne
reçoit jamais un état à moitié modifié par une autre requête.

Le stockage est isolé derrière `GameStore`. Quand la base PostgreSQL du projet sera prête
(tâche P1-02), il suffira d'écrire une autre classe avec les mêmes méthodes.
"""

import hashlib
import hmac
import json
import secrets
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path
from threading import Lock
from typing import Any, Protocol
from uuid import UUID, uuid4

from ..common.events import Event
from ..common.options import IllegalAction
from .campaign import Campaign


class GameNotFound(LookupError):
    """Aucune partie ne correspond à cet identifiant et à ce jeton."""


class StaleVersion(RuntimeError):
    """Le navigateur joue à partir d'un état dépassé (double clic, deuxième onglet)."""


class SaveFailed(RuntimeError):
    """Le tour n'a pas pu être enregistré : il est annulé et peut être rejoué."""


@dataclass
class SavedGame:
    """Contenu exact d'une sauvegarde."""

    game_id: str
    token_hash: str  # jamais le jeton lui-même
    player: str
    seed: int
    actions: list[str | dict[str, Any]] = field(default_factory=list)
    # R-08b : propositions LLM acceptées, par version de l'action qui les a produites.
    # Côté serveur seulement ; absentes quand les agents sont déterministes.
    decisions: dict[str, dict[str, Any]] = field(default_factory=dict)


class GameStore(Protocol):
    """Contrat que tout stockage doit respecter."""

    def load(self, game_id: str) -> SavedGame | None:
        """Retourne la sauvegarde, ou None si elle n'existe pas."""
        ...

    def save(self, saved: SavedGame) -> None:
        """Ajoute ou remplace une sauvegarde."""
        ...


class MemoryStore:
    """Stockage en mémoire : simple et rapide, perdu à l'arrêt du serveur."""

    def __init__(self) -> None:
        self._games: dict[str, SavedGame] = {}

    def load(self, game_id: str) -> SavedGame | None:
        """Retourne la sauvegarde, ou None si elle n'existe pas."""
        return self._games.get(game_id)

    def save(self, saved: SavedGame) -> None:
        """Ajoute ou remplace une sauvegarde."""
        self._games[saved.game_id] = saved


class FileStore:
    """Un fichier JSON par partie : les parties survivent au redémarrage du serveur."""

    def __init__(self, folder: Path) -> None:
        self._folder = folder
        self._folder.mkdir(parents=True, exist_ok=True)

    def _path(self, game_id: str) -> Path:
        """Chemin du fichier. Passer par UUID empêche tout nom comme « ../secret »."""
        return self._folder / f"{UUID(game_id)}.json"

    def load(self, game_id: str) -> SavedGame | None:
        """Lit une sauvegarde sur le disque."""
        path = self._path(game_id)
        if not path.exists():
            return None
        return SavedGame(**json.loads(path.read_text(encoding="utf-8")))

    def save(self, saved: SavedGame) -> None:
        """Écrit à côté puis remplace : une coupure ne laisse jamais un fichier abîmé."""
        path = self._path(saved.game_id)
        temporary = path.with_suffix(".tmp")
        temporary.write_text(json.dumps(asdict(saved)), encoding="utf-8")
        temporary.replace(path)


@dataclass(frozen=True)
class NewGame:
    """Réponse à une création. Le jeton n'est donné que cette fois-là."""

    game_id: str
    token: str
    events: list[Event]
    view: dict[str, Any]


class GameService:
    """Opérations offertes aux routes HTTP."""

    def __init__(self, store: GameStore, llm: Any = None) -> None:
        """Prépare le service au-dessus d'un stockage, sans charger aucune partie.

        `llm` : adaptateur configuré par le serveur, ou None (agents déterministes).
        """
        self._store = store
        self._llm = llm
        self._live: dict[str, Campaign] = {}  # parties déjà reconstruites
        self._lock = Lock()  # deux requêtes ne jouent jamais le même tour ensemble

    def create(self, player: str, seed: int | None = None) -> NewGame:
        """Crée une partie et retourne sa scène d'ouverture."""
        token = secrets.token_urlsafe(32)
        chosen_seed = secrets.randbits(48) if seed is None else seed
        game_id = str(uuid4())
        game = Campaign(player, chosen_seed, game_id=game_id, llm=self._llm)
        saved = SavedGame(game_id, _hash(token), player, chosen_seed)
        with self._lock:
            self._save(saved)
            self._live[saved.game_id] = game
            return NewGame(saved.game_id, token, game.start(), game.view())

    def view(self, game_id: str, token: str) -> dict[str, Any]:
        """Retourne ce que le joueur voit, après avoir vérifié le jeton."""
        with self._lock:
            return self._open(game_id, token)[0].view()

    def play(
        self, game_id: str, token: str, action: str | dict[str, Any], expected_version: int
    ) -> tuple[list[Event] | list[dict[str, Any]], dict[str, Any]]:
        """Joue un tour, le sauvegarde, puis retourne les événements et la nouvelle vue.

        Un tour refusé n'est jamais enregistré. Un tour impossible à enregistrer est
        oublié : la partie sera reconstruite depuis la dernière sauvegarde valable.
        """
        with self._lock:
            game, saved = self._open(game_id, token)
            if game.version != expected_version:
                raise StaleVersion(f"Version actuelle : {game.version}")
            try:
                events = game.play(action)
            except IllegalAction:
                game.take_decisions()  # a refused action keeps no LLM proposal
                # Engines refuse before changing anything (social floors roll back through
                # their snapshot), so the live game stays valid: no costly replay here.
                raise
            except BaseException:
                # Unexpected failure mid-turn: the live game may be half-changed. Forget it;
                # the next request rebuilds it from the saved log.
                self._live.pop(game_id, None)
                raise
            decisions = dict(saved.decisions)
            record = game.take_decisions()
            if record is not None:
                decisions[str(game.version)] = record
            try:
                self._save(replace(saved, actions=[*saved.actions, action], decisions=decisions))
            except SaveFailed:
                del self._live[game_id]
                raise
            return events, game.view()

    def _save(self, saved: SavedGame) -> None:
        """Enregistre, et donne un seul nom à toutes les pannes de disque."""
        try:
            self._store.save(saved)
        except OSError as error:
            raise SaveFailed(saved.game_id) from error

    def _open(self, game_id: str, token: str) -> tuple[Campaign, SavedGame]:
        """Charge une partie. Jeton faux et partie absente donnent la même erreur."""
        saved = self._store.load(game_id)
        if saved is None or not hmac.compare_digest(saved.token_hash, _hash(token)):
            raise GameNotFound(game_id)
        game = self._live.get(game_id)
        # Chaque action augmente la version de 1. Un écart signifie qu'un autre serveur a
        # joué sur la même sauvegarde : on repart alors du fichier.
        if game is None or game.version != len(saved.actions):
            game = self._live[game_id] = _replay(saved, self._llm)
        return game, saved


def _replay(saved: SavedGame, llm: Any = None) -> Campaign:
    """Reconstruit une partie en rejouant ses actions depuis la graine.

    Les propositions LLM enregistrées sont redonnées aux agents : le modèle n'est jamais
    rappelé, et l'état reconstruit est identique (R-08b).
    """
    game = Campaign(saved.player, saved.seed, game_id=saved.game_id, llm=llm)
    for action in saved.actions:
        game.replay_decisions(saved.decisions.get(str(game.version + 1)))
        game.play(action)
        game.take_decisions()
    return game


def _hash(token: str) -> str:
    """Empreinte du jeton : une sauvegarde volée ne permet pas de jouer."""
    return hashlib.sha256(token.encode()).hexdigest()
