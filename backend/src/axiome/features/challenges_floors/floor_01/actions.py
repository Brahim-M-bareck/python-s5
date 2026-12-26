"""Identifiants des actions de l'étage 1.

Ce sont les mots échangés entre le navigateur et le moteur. Ils sont réunis ici pour que
les règles, les agents et les textes parlent des mêmes actions sans dépendre les uns des
autres.
"""

WAIT = "wait"  # laisser passer le tour (« Frapper à la vitre » au dernier appel)

# --- Défi 1 : Le poignet ---
SHOW = "show"  # montrer le code à la lumière : toujours vrai, vu de tous
WHISPER_TRUE = "whisper_true"
WHISPER_FALSE = "whisper_false"
TRY_CODE = "try_code"
FORCE = "force"  # réservé à Adrian

# --- Défi 2 : La porte ---
INSPECT = "inspect"  # examiner son fragment
INSPECT_LEVER = "inspect_lever"  # examiner le levier du seuil
INSERT = "insert"
HOLD = "hold"
PASS_PROMISE = "pass_promise"
PASS_SILENT = "pass_silent"
RETURN = "return"
STAY = "stay"
RELEASE = "release"
KEEP_HOLDING = "keep_holding"

PASSES = (PASS_PROMISE, PASS_SILENT)

# --- Révélation, seulement si le joueur est Emma ---
CONFESS_LETTER = "confess_letter"
HIDE_LETTER = "hide_letter"
