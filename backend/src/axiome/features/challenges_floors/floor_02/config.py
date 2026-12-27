"""Nombres de l'équilibrage de l'étage 2, validés par simulation.

Tous les prix, gains, durées et seuils sont ici, et les textes affichés les relisent.
Seule exception : `places` est lié à l'histoire (« quatre vérités, trois places »). Le
changer demande de réécrire les phrases qui parlent de trois documents.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class FloorTwoConfig:
    """Réglages de l'étage. `frozen=True` interdit de les modifier pendant une partie."""

    # --- Confiance ---
    trust_min: int = -3
    trust_max: int = 3

    # --- Défi 1 : Le dossier ---
    file_turns: int = 3
    file_trust_gain: int = 1  # dossier rendu scellé, ou détruit
    file_trust_loss: int = 1  # dossier gardé

    # --- Défi 2 : Le bureau ---
    places: int = 3  # quatre vérités, trois places : un secret reste dans l'ombre
    deposit_reward: int = 1
    sign_reward: int = 1
    exposed_cost: int = 1  # payé par la personne que le document touche
    withdraw_forbidden_turns: int = 2  # pas de retrait pendant les deux derniers tours
    false_claim_trust_loss: int = 1  # annonce démentie par l'archiviste

    # --- Échec ---
    forger_votes: int = 1  # voix de départ contre qui a déposé ou signé le faux
    broken_word_cost: int = 1  # voter contre quelqu'un malgré sa parole
    pair_failure_cost: int = 3  # à deux, personne ne descend mais chacun paie

    # --- Poids d'une annonce pour un agent (confiance minimale envers celui qui parle) ---
    doubt_min_trust: int = 0  # « c'est un faux » : être neutre suffit pour semer le doute
    vouch_min_trust: int = 1  # « c'est authentique » : il faut déjà un peu de confiance

    # --- Remarques des agents, sans effet sur les points ---
    chairs_noticed_on: int = 1  # tour du bureau où quelqu'un compte les chaises
    silence_noticed: int = 3  # tours d'attente à la suite avant qu'on l'interpelle
    tell_remarks: int = 2  # remarques sur ses gestes, au plus, dans toute la partie

    # --- Coups risqués, décidés par la graine (chances sur 100) ---
    # Grâce à eux, signer sans lire est dangereux dès les premiers tours.
    victor_trap_chance: int = 90  # il dépose la copie d'un secret pour faire réagir
    adrian_rush_chance: int = 60  # il dépose trop tôt la lettre qui n'accuse personne
    adrian_rush_turns: tuple[int, int] = (2, 3)  # premier et dernier tour possibles

    # --- Tour où les agents perdent patience ---
    # Les mêmes tours servent à trois et à quatre. À trois, deux compositions ne réussissaient
    # qu'à 47 et 54 %, surtout parce que Victor retirait son propre aveu. Ce défaut corrigé,
    # chaque composition dépasse 68 % : aucun de ces nombres n'a dû changer.
    victor_confesses: int = 5
    victor_signs_blindly: int = 5
    adrian_deposits_blindly: int = 5
    emma_deposits_others: int = 5
    emma_confesses: int = 6

    def desk_turns(self, survivors: int) -> int:
        """Moins il y a de survivants, plus il faut de tours pour tout examiner."""
        return {4: 7, 3: 8, 2: 10}[survivors]


DEFAULT_CONFIG = FloorTwoConfig()
