"""Tous les textes de l'étage 6, en français. Les autres langues : `translations/floor_06.py`.

Les règles demandent une phrase par une fonction ou une constante ; elles ne contiennent aucun
texte. Les nombres viennent de `config.py`.
"""

from ..common.characters import first_name
from ..common.text import tr
from . import actions
from .state import Event, FloorSixState

# ---------------------------------------------------------------- 1. règles affichées

RULE = (
    "Il y a une protection de moins que de survivants. Chacun peut en attribuer une, à soi ou à "
    "un autre, sans retour. À {price} crédits, le fonds commun paie une unité de plus."
)
RULE_SOLO = (
    "Vous êtes [you:seul|seule] : aucune protection gratuite. Le fonds ({price} crédits) ou un "
    "jeton de protection peuvent encore vous couvrir."
)
STAKES = "Après {turns} tours, chaque survivant sans protection perd {loss} d'intégrité."


def rule(state: FloorSixState) -> str:
    price = state.config.extra_unit_price
    return tr(RULE_SOLO if state.solo else RULE, price=price, you=first_name(state.player))


def stakes(state: FloorSixState) -> str:
    cfg = state.config
    return tr(STAKES, turns=cfg.max_turns, loss=cfg.timeout_integrity_loss)


# ---------------------------------------------------------------- 2. textes des actions

WAIT_TEXT = ("Attendre", "Ne rien faire ce tour-ci.")
CLAIM_SELF = "Prendre une protection pour vous"
CLAIM_SELF_HINT = "Une seule attribution par personne, et sans retour."
CLAIM_OTHER = "Attribuer une protection à {name}"
CLAIM_OTHER_HINT = "Votre seule attribution, et sans retour."
GIVE = "Céder votre protection à {name}"
GIVE_HINT = "Vous redevenez [you:exposé|exposée] à la pénalité."
TOKEN_SELF = "Utiliser un jeton de protection sur vous"
TOKEN_OTHER = "Utiliser un jeton de protection sur {name}"
TOKEN_HINT = "Jetons restants : {count}."
FUND = "Verser {amount} [amount=1:crédit|crédits] au fonds"
FUND_HINT = "Fonds : {fund} sur {price}. Un versement qui dépasserait le prix est refusé."


def option_text(state: FloorSixState, action: str) -> tuple[str, str]:
    """Texte et aide d'une action du joueur."""
    me = state.player
    you = first_name(me)
    parsed = actions.parse(action)
    if parsed is None:
        return WAIT_TEXT
    kind, value = parsed
    if kind == actions.FUND:
        cfg = state.config
        hint = tr(FUND_HINT, fund=state.fund, price=cfg.extra_unit_price)
        return tr(FUND, amount=int(value)), hint
    name = first_name(value)
    if kind == actions.CLAIM:
        if value == me:
            return tr(CLAIM_SELF, you=you), CLAIM_SELF_HINT
        return tr(CLAIM_OTHER, name=name), CLAIM_OTHER_HINT
    if kind == actions.GIVE:
        return tr(GIVE, name=name), tr(GIVE_HINT, you=you)
    label = tr(TOKEN_SELF, you=you) if value == me else tr(TOKEN_OTHER, name=name)
    return label, tr(TOKEN_HINT, count=state.tokens(me))


# ---------------------------------------------------------------- 3. événements

CONTRIBUTED = "{name} verse {amount} [amount=1:crédit|crédits] au fonds commun."
FUND_REFUSED = "Versement refusé : le fonds dépasserait le prix de l'unité."
FUND_ALREADY_PAID = "Versement refusé : l'unité de plus est déjà payée."
UNIT_FUNDED = "Le fonds est plein : une unité de protection de plus sort du distributeur."
PROTECTED_SELF = "{name} prend une protection pour [name:lui|elle]."
PROTECTED_OTHER = "{name} attribue une protection à {other}."
PROTECTED_GIFT = "{name} cède sa protection à {other}."
PROTECTED_TOKEN = "{name} utilise un jeton de protection sur {other}."
PROTECTED_TOKEN_SELF = "{name} utilise un jeton de protection sur [name:lui|elle]-même."
PROTECT_REFUSED = "Trop tard : plus de protection possible pour {name} à ce moment du tour."
ALL_PROTECTED = "Chaque survivant porte une protection. Le sas s'ouvre."
TIMEOUT = "Le temps est écoulé. La pénalité frappe ceux qui n'ont rien."
ELIMINATED = "{name} s'effondre : [name:il|elle] ne se relèvera pas."


def contributed(who: str, amount: int) -> str:
    return tr(CONTRIBUTED, name=first_name(who), amount=amount)


def fund_refused(amount: int, already_paid: bool) -> str:
    return tr(FUND_ALREADY_PAID if already_paid else FUND_REFUSED, amount=amount)


def protected(by: str, beneficiary: str, source: str) -> str:
    name, other = first_name(by), first_name(beneficiary)
    if source == "gift":
        return tr(PROTECTED_GIFT, name=name, other=other)
    if source == "token":
        if by == beneficiary:
            return tr(PROTECTED_TOKEN_SELF, name=name)
        return tr(PROTECTED_TOKEN, name=name, other=other)
    if by == beneficiary:
        return tr(PROTECTED_SELF, name=name)
    return tr(PROTECTED_OTHER, name=name, other=other)


def protect_refused(beneficiary: str) -> str:
    return tr(PROTECT_REFUSED, name=first_name(beneficiary))


def eliminated(who: str) -> str:
    return tr(ELIMINATED, name=first_name(who))


# ---------------------------------------------------------------- 4. ouverture et bilan

OPENING = "Un vestiaire, un distributeur, un sas. « Il manque une protection. Laquelle ? »"
OPENING_STOCK = (
    "Le distributeur contient {count} [count=1:protection|protections] pour {people} survivants."
)
OPENING_SOLO = "Le distributeur est vide. Vous êtes [you:seul|seule] face au sas."


def opening(state: FloorSixState) -> list[Event]:
    me = state.player
    if state.solo:
        text = tr(OPENING_SOLO, you=first_name(me))
    else:
        text = tr(OPENING_STOCK, count=state.stock, people=len(state.survivors))
    return [Event("intro", text=OPENING), Event("intro", me, text=text)]


SUCCESS_TITLE = "Réussite : tout le monde est protégé."
FAILURE_TITLE = "Échec : la pénalité, puis la sortie de secours."
FACT_TURN = "Le sas s'est ouvert au tour {turn}."
FACT_PROTECTED_BY = "Votre protection vient de {name}."
FACT_PROTECTED_SELF = "Vous vous êtes [you:protégé|protégée]."
FACT_UNPROTECTED = "Vous n'aviez pas de protection à la clôture."
FACT_FUND = "Le fonds commun a payé une unité de plus."
FACT_ELIMINATED = "{name} n'a pas survécu à la pénalité."


def summary_title(state: FloorSixState) -> str:
    return SUCCESS_TITLE if state.success else FAILURE_TITLE


def summary_facts(state: FloorSixState) -> list[str]:
    """Ce que le joueur a vu : jamais un objectif privé (RESCUE reste sur le serveur)."""
    me = state.player
    you = first_name(me)
    facts: list[str] = []
    if state.success:
        facts.append(tr(FACT_TURN, turn=state.turn))
    protection = state.protections.get(me)
    if protection is None:
        facts.append(tr(FACT_UNPROTECTED))
    elif protection.by == me:
        facts.append(tr(FACT_PROTECTED_SELF, you=you))
    else:
        facts.append(tr(FACT_PROTECTED_BY, name=first_name(protection.by)))
    if state.extra_funded:
        facts.append(tr(FACT_FUND))
    for who in state.eliminated_here:
        facts.append(tr(FACT_ELIMINATED, name=first_name(who)))
    return facts
