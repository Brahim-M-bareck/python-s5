"""Validate documentation contracts and fixtures; never execute game rules."""

from __future__ import annotations

import copy
import json
import re
from pathlib import Path
from typing import Any

import yaml
from jsonschema import Draft202012Validator, FormatChecker, ValidationError
from referencing import Registry, Resource

ROOT = Path(__file__).resolve().parent
CONTRACTS = ROOT / "contracts"
ROLES = {"victor", "lena", "adrian", "emma"}

# Expected vocabulary of the existing candidate configurations, not rule handlers.
FLOOR_CONTRACTS = {
    "fragment_collection": ("distinct_valid_fragments_gte", {
        "collect_fragment": {"fragment_id": "id"},
        "submit_fragment": {"fragment_id": "id", "value": "string"}}),
    "document_verification": ("distinct_verified_authentic_gte", {
        "collect_document": {"document_id": "id"},
        "verify_document": {"document_id": "id"}}),
    "secret_cooperation": ("same_turn_cooperation_gte", {
        "cooperate": {}, "keep_reward": {}}),
    "market_deposit": ("energy_cells_deposited_gte", {
        "buy": {"item_id": "id", "amount": "positive_integer"},
        "deposit_energy": {"amount": "positive_integer"}}),
    "paired_console": ("both_console_activation_window", {
        "activate_console": {"console_id": "id", "code": "string"}}),
    "protection_allocation": ("all_active_protected", {
        "claim_protection": {"beneficiary_id": "role_id"},
        "give_protection": {"beneficiary_id": "role_id"},
        "contribute_credit": {"amount": "positive_integer"},
        "use_protection_token": {"beneficiary_id": "role_id"}}),
    "evidence_trial": ("vote_resolved", {
        "present_evidence": {"evidence_id": "id"},
        "accuse": {"target_id": "role_id", "evidence_id": "id"},
        "abstain": {}}),
    "station_reveal": ("distinct_activations_gte", {
        "activate_station": {"station_id": "id"},
        "read_file": {"role_id": "role_id"},
        "grant_file_access": {"target_id": "role_id"},
        "publish_file": {"role_id": "role_id"}}),
    "energy_contribution": ("energy_gte_scaled_threshold", {
        "contribute_energy": {
            "resource": "integrity_or_credit_or_energy_cell",
            "amount": "positive_integer"}}),
    "final_vote": ("final_choice_resolved", {
        "freedom": {}, "control": {}, "reveal": {}}),
}


class DocumentationError(ValueError):
    """A documentary invariant failed."""


class UniqueKeyLoader(yaml.SafeLoader):
    """Safe YAML loader rejecting duplicate keys instead of silently overriding."""


def unique_yaml_mapping(loader: UniqueKeyLoader, node, deep: bool = False) -> dict:
    loader.flatten_mapping(node)
    result = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        require(key not in result, f"duplicate YAML key {key}")
        result[key] = loader.construct_object(value_node, deep=deep)
    return result


UniqueKeyLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG,
                                unique_yaml_mapping)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise DocumentationError(message)


def read_json(path: Path) -> Any:
    def unique_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, value in pairs:
            require(key not in result, f"{path.name}: duplicate JSON key {key}")
            result[key] = value
        return result

    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)


def walk(value: Any):
    if isinstance(value, dict):
        yield value
        for item in value.values():
            yield from walk(item)
    elif isinstance(value, list):
        for item in value:
            yield from walk(item)


def validate_floor(floor: dict[str, Any], validate) -> None:
    validate("floor-config", floor)
    number = floor["number"]
    handler = floor["handler"]
    require(floor["id"] == f"floor_{number:02}", "floor ID/number mismatch")
    require(floor["map_ref"] == f"maps/floor_{number:02}.json", "map reference mismatch")
    condition, expected_actions = FLOOR_CONTRACTS[handler]
    require(floor["success"]["condition"] == condition, "handler/success mismatch")
    actions = floor["actions"]
    require(len({a["id"] for a in actions}) == len(actions), "duplicate action ID")
    require({a["id"]: a["params"] for a in actions} == expected_actions,
            "handler action IDs or parameter types mismatch")
    vote_ids = {"accuse", "abstain", "freedom", "control", "reveal"}
    for action in actions:
        expected_type = "VOTE" if action["id"] in vote_ids else "CHALLENGE_ACTION"
        require(action["action_type"] == expected_type, "action type mismatch")
    transition = floor["transition"]
    require(transition["on_success"] == ("finish_game" if number == 10 else "next_floor"),
            "success transition mismatch")
    require(transition["on_failure"] == ("finish_game" if number == 10 else "emergency_exit"),
            "failure transition mismatch")
    settings = floor["settings"]
    threshold_keys = {
        "fragment_collection": "required_distinct",
        "document_verification": "required_authentic",
        "secret_cooperation": "cooperation_threshold",
        "market_deposit": "required_energy_cells",
        "station_reveal": "required_activations",
    }
    if handler in threshold_keys:
        require(floor["success"].get("threshold") == settings[threshold_keys[handler]],
                "duplicated success threshold mismatch")
    else:
        require("threshold" not in floor["success"], "unexpected success threshold")
    for collection, key in [("fragments", "id"), ("documents", "id"),
                            ("market", "item_id"), ("consoles", "id")]:
        if collection in settings:
            ids = [entry[key] for entry in settings[collection]]
            require(len(set(ids)) == len(ids), f"duplicate {collection} reference")
    if handler == "fragment_collection":
        require(settings["fragment_count"] == len(settings["fragments"]), "fragment count")
        require(settings["required_distinct"] <= settings["fragment_count"], "fragment threshold")
    if handler == "document_verification":
        require(settings["required_authentic"] <= sum(d["authentic"] for d in settings["documents"]),
                "authentic document threshold")
    if handler == "market_deposit":
        energy_stock = sum(i["stock"] for i in settings["market"] if i["item_id"] == "energy_cell")
        require(settings["required_energy_cells"] <= energy_stock, "energy stock threshold")
    if handler == "paired_console":
        require({c["clue_zone"] for c in settings["consoles"]} == {"A", "B"}, "console zones")
        require(settings["solo_max_turn_difference"] < floor["max_turns"], "solo time window")
    if handler == "station_reveal":
        require(settings["required_activations"] <= settings["station_count"], "station threshold")
        require(len(settings["narrative_fragments"]) == settings["station_count"], "narrative fragments")
    if handler in {"evidence_trial", "final_vote"}:
        discussion = settings.get("deliberation_turns", settings.get("discussion_turns"))
        vote = settings.get("vote_turn", settings.get("primary_vote_turn"))
        require(max(discussion) < vote <= floor["max_turns"], "vote schedule")
        if "runoff_turn" in settings:
            require(vote < settings["runoff_turn"] <= floor["max_turns"], "runoff schedule")
    failure = floor["failure"]
    require(failure["condition"] == ("not_applicable" if number in {7, 10} else "timeout"),
            "failure condition mismatch")
    require(failure["target"] == ("none" if number in {7, 10} else
                                  "unprotected_survivors" if number == 6 else "all_survivors"),
            "failure audience mismatch")


def validate_snapshot(snapshot: dict[str, Any], validate) -> None:
    validate("snapshot", snapshot)
    for role, char in snapshot["characters"].items():
        require(role == char["character_id"], "snapshot role mismatch")
    pairs = {(r["source_id"], r["target_id"]) for r in snapshot["relationships"]}
    require(pairs == {(a, b) for a in ROLES for b in ROLES if a != b}, "relationship pairs")
    state = snapshot["floor_state"]
    require(state["floor_id"] == f"floor_{snapshot['current_floor']:02}", "snapshot floor mismatch")
    validate("handler-state", state["handler_state"], f"/$defs/{state['handler']}")
    alliances = {a["alliance_id"] for a in snapshot["alliances"]}
    for commitment in snapshot["commitments"]:
        require(commitment["alliance_id"] in alliances, "dangling commitment alliance")


def main() -> None:
    schemas = {p.stem.removesuffix(".schema"): read_json(p)
               for p in sorted(CONTRACTS.glob("*.schema.json"))}
    registry = Registry().with_resources([
        ((CONTRACTS / f"{name}.schema.json").as_uri(), Resource.from_contents(schema))
        for name, schema in schemas.items()
    ])
    ref_count = 0
    for name, schema in schemas.items():
        Draft202012Validator.check_schema(schema)
        resolver = registry.resolver((CONTRACTS / f"{name}.schema.json").as_uri())
        for node in walk(schema):
            if "$ref" in node:
                ref = node["$ref"]
                require(not re.match(r"^[a-z]+:", ref) and ".." not in ref,
                        "external schema reference forbidden")
                resolver.lookup(ref)
                ref_count += 1

    def validate(name: str, value: Any, pointer: str = "") -> None:
        uri = (CONTRACTS / f"{name}.schema.json").as_uri()
        Draft202012Validator({"$ref": uri + ("#" + pointer if pointer else "")},
                             registry=registry, format_checker=FormatChecker()).validate(value)

    examples = {}
    for path in sorted(CONTRACTS.glob("*.example.json")):
        name = path.name.removesuffix(".example.json")
        examples[name] = read_json(path)
        validate(name, examples[name])

    decisions = read_json(ROOT / "decisions.json")["decisions"]
    decision_ids = {d["id"] for d in decisions}
    require(len(decision_ids) == len(decisions) == 17, "decision IDs/count")
    decision_text = (ROOT / "DECISIONS_A_VALIDER.md").read_text(encoding="utf-8")
    for decision in decisions:
        require(decision["status"] == "PENDING" and decision["approval"] is None,
                "candidate revision cannot invent an approval")
        require(f"## {decision['id']} —" in decision_text, "missing decision section")

    floors = [yaml.load(p.read_text(encoding="utf-8"), Loader=UniqueKeyLoader)
              for p in sorted((ROOT / "content/floors").glob("*.yaml"))]
    require([f["number"] for f in floors] == list(range(1, 11)), "ten ordered floors required")
    require(sum(f["max_turns"] for f in floors) == 70, "candidate turn ceiling changed")
    require({f["handler"] for f in floors} == set(FLOOR_CONTRACTS), "handler catalogue mismatch")
    for floor in floors:
        validate_floor(floor, validate)
    annexes = (ROOT / "docs/ANNEXES.md").read_text(encoding="utf-8")
    snippets = re.findall(r"```(json|yaml)\n(.*?)\n```", annexes, flags=re.S)
    require(len(snippets) == 2, "annex sample catalogue changed")
    for language, snippet in snippets:
        if language == "json":
            value = json.loads(snippet)
            validate("turn-request", value)
            require(value == examples["turn-request"], "annex JSON example drift")
        else:
            value = yaml.load(snippet, Loader=UniqueKeyLoader)
            validate_floor(value, validate)
            require(value == floors[2], "annex floor 3 example drift")
    narrative = (ROOT / "docs/NARRATIVE.md").read_text(encoding="utf-8")
    rows = re.findall(r"^\| (\d+) \| ([^|]+) \| (\d+) \|", narrative, flags=re.M)
    require(len(rows) == 10, "narrative floor catalogue incomplete")
    for (number, title, turns), floor in zip(rows, floors):
        require((int(number), title.strip(), int(turns)) ==
                (floor["number"], floor["title"], floor["max_turns"]),
                "narrative/YAML title or duration drift")
    profiles = [yaml.load(p.read_text(encoding="utf-8"), Loader=UniqueKeyLoader)
                for p in sorted((ROOT / "content/characters").glob("*.yaml"))]
    require(len(profiles) == 4 and {p["id"] for p in profiles} == ROLES, "four unique profiles")
    require(len({p["objective_handler"] for p in profiles}) == 4, "distinct candidate objectives")
    for profile in profiles:
        validate("character-profile", profile)
    for item in floors + profiles:
        require(set(item["decision_refs"]) <= decision_ids, "unknown decision reference")

    validate_snapshot(examples["snapshot"], validate)
    for profile in profiles:
        progress = examples["snapshot"]["characters"][profile["id"]]["objective_progress"]
        require(progress["objective_handler"] == profile["objective_handler"],
                "snapshot/profile objective reference mismatch")
    observation = examples["agent-observation"]
    require(observation["character_id"] == observation["self"]["character_id"] ==
            observation["profile_id"], "observation identity mismatch")
    require(all(r["source_id"] == observation["character_id"]
                for r in observation["relationships"]), "foreign outgoing relationship")
    require(schemas["turn-request"]["properties"]["plan"] == {"$ref": "turn-plan.schema.json"},
            "TurnPlan must be shared by reference")
    require(any(branch["properties"]["payload"] == {"$ref": "player-state.schema.json"}
                for branch in schemas["public-event"]["oneOf"]), "PlayerState must be shared")

    # Contract branch examples built in memory, not game simulations.
    role = "victor"
    uid = "35bed104-4fab-48fe-ac90-0537e2d73f68"
    terms = {"kind": "COOPERATE_NEXT", "obligors": [role], "beneficiaries": ["lena"],
             "due_turn": 5, "subject_id": "floor_03"}
    proposal = {"proposal_id": uid, "sender_id": role, "recipient_id": "lena",
                "created_turn": 3, "answer_from_turn": 4, "expires_turn": 6,
                "status": "PROPOSED", "terms": {"kind": "ALLIANCE", "duration_turns": 3,
                                               "commitment": terms}}
    validate("definitions", proposal, "/$defs/proposal")
    validate("turn-plan", {"movement": None, "action": {"type": "PROPOSE_ALLIANCE",
             "target_id": "lena", "commitment": terms, "duration_turns": 3}})
    movement = {"sequence_number": 13, "state_version": 4, "turn_number": 4,
                "type": "movement.resolved", "payload": {"actor_id": role,
                    "map_id": "floor_03", "content_version": "candidate-1.1", "segments": [
                    {"path": [{"x": 4, "y": 4}, {"x": 4, "y": 5}],
                     "entry": "VISIBLE", "exit": "DISAPPEARED"}]}}
    validate("public-event", movement)

    negative_count = 0

    def reject(name: str, value: Any, checker=None) -> None:
        nonlocal negative_count
        try:
            if checker:
                checker(value, validate)
            else:
                validate(name, value)
        except (ValidationError, DocumentationError):
            negative_count += 1
            return
        raise DocumentationError(f"invalid {name} fixture accepted")

    for mutation in [lambda f: f.update(settings={}),
                     lambda f: f["settings"].update(cooperation_threshold=-1),
                     lambda f: f["settings"].update(unknown=True),
                     lambda f: f["success"].update(threshold=-1),
                     lambda f: f["success"].update(condition="unknown"),
                     lambda f: f["success"].update(threshold=3),
                     lambda f: f["actions"].append(copy.deepcopy(f["actions"][0])),
                     lambda f: f["actions"][0]["params"].update(secret="string"),
                     lambda f: f["transition"].update(on_failure="finish_game")]:
        candidate = copy.deepcopy(floors[2])
        mutation(candidate)
        reject("floor-config", candidate, validate_floor)
    candidate = copy.deepcopy(examples["player-state"])
    candidate["world_facts"] = {"secret": "must not be public"}
    reject("player-state", candidate)
    candidate = copy.deepcopy(observation)
    candidate["other_memories"] = {}
    reject("agent-observation", candidate)
    candidate = copy.deepcopy(examples["snapshot"])
    candidate["characters"]["victor"]["character_id"] = "lena"
    reject("snapshot", candidate, validate_snapshot)
    candidate = copy.deepcopy(examples["snapshot"])
    candidate["relationships"][0] = copy.deepcopy(candidate["relationships"][1])
    reject("snapshot", candidate, validate_snapshot)
    candidate = copy.deepcopy(profiles[0])
    del candidate["traits"]
    reject("character-profile", candidate)

    link_count = 0
    for path in ROOT.rglob("*.md"):
        for link in re.findall(r"!?\[[^\]]*\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
            target = link.split("#", 1)[0]
            if target and not re.match(r"^[a-z]+:", target):
                require((path.parent / target).exists(), f"broken link {path.name}: {link}")
                link_count += 1
    for name in ["architecture", "classes", "erd", "sequence", "states"]:
        for extension in ["dot", "svg", "png"]:
            require((ROOT / "diagrams" / f"{name}.{extension}").is_file(), "missing diagram")

    missing_maps = sum(not (ROOT / "content" / f["map_ref"]).is_file() for f in floors)

    print(f"OK : {len(schemas)} schémas, {ref_count} références JSON locales, "
          f"{len(examples)} exemples fichiers, 3 fixtures de branches.")
    print(f"OK : {len(floors)} configurations typées, {len(profiles)} profils, "
          f"{len(decisions)} décisions en attente, {link_count} liens Markdown.")
    print(f"OK : {negative_count} cas négatifs documentaires rejetés.")
    print("OK : 2 exemples intégrés aux annexes ; catalogue narratif aligné sur les dix YAML.")
    print(f"À PRODUIRE : {missing_maps} cartes référencées absentes (non validées).")
    print("LIMITES : aucun moteur, carte réelle, LLM, worker, frontend, performance ou restauration testé.")
    print("SQL : vérification séparée obligatoire ; ce script n'exécute pas PostgreSQL.")


if __name__ == "__main__":
    main()
