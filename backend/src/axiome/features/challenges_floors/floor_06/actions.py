"""Identifiants des actions de l'étage 6 : les mots échangés entre le navigateur et le moteur.

claim:<bénéficiaire>   prendre une unité du stock pour soi ou pour un autre (claim_protection)
give:<bénéficiaire>    céder sa propre protection (give_protection)
token:<bénéficiaire>   consommer un jeton de protection (use_protection_token)
fund:<montant>         verser des crédits au fonds commun (contribute_credit)
"""

WAIT = "wait"
CLAIM = "claim"
GIVE = "give"
TOKEN = "token"
FUND = "fund"

KINDS = (CLAIM, GIVE, TOKEN, FUND)


def make(kind: str, value: str | int) -> str:
    return f"{kind}:{value}"


def parse(action: str) -> tuple[str, str] | None:
    """`claim:lena` -> ("claim", "lena") ; `wait` ou toute forme inconnue -> None."""
    kind, sep, value = action.partition(":")
    if not sep or kind not in KINDS or not value or ":" in value:
        return None
    return kind, value
