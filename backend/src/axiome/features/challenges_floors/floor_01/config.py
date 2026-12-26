"""Nombres de l'équilibrage de l'étage 1.

Tous les prix, gains, durées et seuils sont ici, et les textes affichés les relisent : on
peut les changer sans toucher ni aux règles ni aux phrases. Seule exception : la clé compte
toujours trois vrais fragments et un N, distribués par `state.new_state`.
Les valeurs viennent des simulations faites pour le scénario (2 000 parties par cas).
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class FloorConfig:
    """Réglages de l'étage. `frozen=True` interdit de les modifier pendant une partie."""

    # --- Départ ---
    starting_points: int = 5
    trust_min: int = -3
    trust_max: int = 3

    # --- Défi 1 : Le poignet ---
    wrist_turns: int = 4
    locker_reward: int = 1  # ouvrir son propre coffre
    wrong_code_cost: int = 1  # essayer un code faux
    lie_reward: int = 1  # gain du menteur quand sa victime essaie le code
    lie_trust_loss: int = 2  # confiance perdue quand le mensonge est découvert

    # --- Défi 2 : La porte ---
    door_turns: int = 8
    fragments_needed: int = 3  # lié aux trois vrais fragments distribués au départ
    insert_reward: int = 1
    hoarding_turn: int = 3  # fin de ce tour : la serrure se complète toute seule
    hiding_cost: int = 2  # prix payé par celui qui CACHE encore un fragment
    holder_reward: int = 1  # une seule fois, au premier passage permis
    return_cost: int = 1  # revenir tenir le levier du seuil
    last_call_cost: int = 2  # revenir au tout dernier appel
    shut_cost: int = 1  # lâcher le levier alors que personne n'est revenu
    failure_cost: int = 1  # payé par chacun de ceux qui sont à l'abri
    broken_promise_cost: int = 1  # payé en plus par qui avait dit « Je reviens »

    # --- Seuils des agents ---
    emma_waits: int = 1  # tours sans volontaire avant qu'Emma prenne le levier
    backup_waits: int = 2  # tours sans volontaire avant que le plus pauvre s'y colle
    emma_min_trust: int = 1
    lena_min_trust: int = 1
    lena_min_points: int = 7
    victor_min_trust: int = 2  # inatteignable à cet étage : Victor ne revient jamais
    adrian_abandoned_turns: int = 3


DEFAULT_CONFIG = FloorConfig()
