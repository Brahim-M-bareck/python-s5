"""Private observation given to one agent's LLM proposer (D08: its own data plus public state)."""

from __future__ import annotations

from .agents import PROFILE_GOALS
from .models import ROLE_ORDER, impression
from .table import SocialTable


def agent_observation(table: SocialTable, actor: str) -> dict:
    me = table.chars[actor]
    memory = table.memories[actor]
    return {
        "personnage": actor,
        "objectif_individuel": PROFILE_GOALS.get(actor, ""),
        "tour_global": table.global_turn,
        "mes_credits": me.credits,
        "mon_integrite": me.integrity,
        "mes_cellules": me.energy_cells.get(actor, 0),
        "mon_inventaire": dict(me.inventory),
        "ma_memoire": {
            "promesses_tenues_recues_de": dict(memory.fulfilled_by),
            "trahisons_subies_de": dict(memory.betrayed_by),
            "nb_trahisons_subies": memory.betrayals_suffered,
            "conversations_recentes": [dict(c) for c in memory.conversations[-5:]],
            "offres_en_attente": dict(memory.pending_offers),
            "dernieres_reponses": dict(memory.answered_offers),
        },
        "mes_impressions": {t: impression(me.relation_to(t)) for t in ROLE_ORDER if t != actor},
        "etat_public_groupe": [
            {
                "id": r,
                "credits": table.chars[r].credits,
                "integrite": table.chars[r].integrity,
                "elimine": table.chars[r].eliminated,
            }
            for r in ROLE_ORDER
        ],
        "ma_note_privee": table.private_notes.get(actor, ""),
    }
