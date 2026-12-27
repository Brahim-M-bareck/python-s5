"""Identifiants des actions de l'étage 2.

Ce sont les mots échangés entre le navigateur et le moteur. Ils sont réunis ici pour que
les règles, les agents et les textes parlent des mêmes actions sans dépendre les uns des
autres.

Au bureau et au vote, une action vise quelque chose : elle s'écrit « verbe:cible », par
exemple « sign:doc_3 » ou « vote:lena ».
"""

WAIT = "wait"  # laisser passer le tour

# --- Défi 1 : Le dossier ---
READ_FILE = "read_file"  # briser le sceau
RETURN_FILE = "return_file"
SHRED_FILE = "shred_file"
KEEP_FILE = "keep_file"

# --- Défi 2 : Le bureau ---
EXAMINE = "examine"
CLAIM_TRUE = "claim_true"  # déclarer authentique, sincèrement ou non
CLAIM_FALSE = "claim_false"
DEPOSIT = "deposit"
SIGN = "sign"
WITHDRAW = "withdraw"

# --- Échec ---
VOTE = "vote"


def compose(verb: str, target: str) -> str:
    """Écrit une action qui vise un document ou une personne."""
    return f"{verb}:{target}"


def split(action: str) -> tuple[str, str]:
    """Sépare le verbe et la cible. La cible est vide pour une action simple."""
    verb, _, target = action.partition(":")
    return verb, target
