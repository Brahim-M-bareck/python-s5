"""Identifiants courts (40 caractères maximum), sans changer le contrat HTTP."""

WAIT = "wait"
PRESENT = "present_evidence"
ACCUSE = "accuse"
ABSTAIN = "abstain"


def present(evidence_id: str) -> str:
    return f"{PRESENT}:{evidence_id}"


def accuse(target_id: str, evidence_id: str) -> str:
    return f"{ACCUSE}:{target_id}:{evidence_id}"
